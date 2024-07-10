import datetime
import glob
import json
import logging
import os
import time

from datacube.datacube_redis import config
from datacube.datacube_redis.redis_module import redis_access
from gdalcubepy import gdalcubes as gcp

logging.basicConfig(level=logging.INFO)


def utils_log_times(start_time, end_time) -> str:
    start_dt = datetime.datetime.fromtimestamp(start_time)
    end_dt = datetime.datetime.fromtimestamp(end_time)
    return (f"{end_time - start_time},"
            f"{start_dt.strftime('%Y-%m-%d %H:%M:%S')},"
            f"{end_dt.strftime('%Y-%m-%d %H:%M:%S')}")


def are_chunks_in_progress(files_dest):
    files_in_progres = glob.glob(f"{files_dest}/*.PROCESS")
    any_file_in_progres = any(files_in_progres)
    if any_file_in_progres:
        logging.info(f"Consumer | Are chunks in progress? | True.")
        return True
    logging.info(f"Consumer | Are chunks in progress? | False.")
    return False


def gcp_merge(cube, files_dest):
    logging.info("Consumer | Merge | Start...")
    start_time = time.time()
    # cube = gcp.create_image_collection_cube(
    #     f"{os.getcwd()}/Python/results/new_image_collection_from_txt_file.db")

    # output_merge = "Python/results/test3"
    output_merge = f"{files_dest}"
    logging.info(f"Consumer | Merge | Folder {output_merge}")

    output_file_merge = "result"
    logging.info(f"Consumer | Merge | File {output_file_merge}")

    # gcp.merge_chunks(cube, f"Python/results/test5", "result")
    gcp.merge_chunks(cube, output_merge, output_file_merge)
    end_time = time.time()

    log_duration = utils_log_times(start_time, end_time)
    logging.info(f"Consumer | Merge | seconds,start,end | {log_duration}")
    logging.info(f"Consumer | Merge | End.")


# def process_message(db, message_json: str):
def process_message(message_json: str, distributed_system: bool = False, db=None, lock=None):
    logging.info("Consumer | Main | Writing chunks...")
    consumed_message = json.loads(message_json)
    task_id = consumed_message["task_id"]
    chunk_id = consumed_message['chunk_id']
    output_image_collection = consumed_message['output_image_collection']
    files_dest = consumed_message['files_dest']
    chunks_name = consumed_message['chunks_name']
    chunk_size_time = consumed_message['chunk_size_time']
    chunk_size_x = consumed_message['chunk_size_x']
    chunk_size_y = consumed_message['chunk_size_y']
    state = consumed_message['state']

    # cube = gcp.create_image_collection_cube(output_image_collection, chunk_size_time, chunk_size_x, chunk_size_y)

    # Write single chunk netcdf
    # is_chunk_empty = gcp.is_chunk_empty(cube, chunk_id)
    # logging.info(f"Consumer | Main | Chunk Id {chunk_id} is empty {is_chunk_empty}.")
    start_time = time.time()
    # if not is_chunk_empty:
    logging.info(f"Consumer | Main | Start processing Chunk Id {chunk_id} ...")
    output_chunk = f"{files_dest}/{chunks_name}{chunk_id}.nc"

    logging.info(f"output_image_collection {output_image_collection}")
    logging.info(f"output_chunk {output_chunk}")
    logging.info(f"chunk_id {chunk_id}")

    # Create tag for chunk
    file_in_process = f"{files_dest}/{task_id}_{chunk_id}.PROCESS"
    file_empty = f"{files_dest}/{task_id}_{chunk_id}.EMPTY"
    file_success = f"{files_dest}/{task_id}_{chunk_id}.SUCCESS"

    if state == 0:
        is_empty = gcp.write_single_chunk_netcdf(
            output_image_collection, output_chunk, chunk_id, chunk_size_time, chunk_size_x, chunk_size_y
        )
        if is_empty:
            os.rename(file_in_process, file_empty)
        else:
            os.rename(file_in_process, file_success)
            message_total_chunks = dict(
                task_id=task_id,
                chunk_id=chunk_id,
                output_image_collection=output_image_collection,
                chunks_name="",
                chunk_size_time=chunk_size_time,
                chunk_size_x=chunk_size_x,
                chunk_size_y=chunk_size_y,
                files_dest=files_dest,
                total_chunks=10,
                empty_chunks=0,
                state=1,  # DONE -> Ready to merge
            )

            if distributed_system:
                message_json_total_chunks = json.dumps(message_total_chunks)
                logging.info(f"PORT {config.redis_port} redis")
                redis_access.redis_queue_push(config, db, message_json_total_chunks)
    elif state == 1:
        logging.info(f"Merge in redis queue ... | chunk_id {chunk_id}")
        # Needed to avoid overwrite the result file,
        # when two task are executed at the same time in different pods
        if lock.acquire_lock():
            try:
                # Critical section of code
                logging.info("Lock acquired, processing task...")
                merge_second_redis_queue(
                    task_id, files_dest, output_image_collection, chunk_id,
                    chunk_size_time, chunk_size_x, chunk_size_y,
                    db
                )
            finally:
                lock.release_lock()
                logging.info("Lock released")
        else:
            logging.info("Failed to acquire lock")

    logging.info(f"Consumer | Main | Chunk Id {chunk_id} processed")
    end_time = time.time()
    log_duration = utils_log_times(start_time, end_time)
    logging.info(f"Consumer | Main | seconds,start,end | {log_duration}")
    logging.info(f"Consumer | Main | End.")


# def merge_second_redis_queue(message):
def merge_second_redis_queue(
        task_id, files_dest, output_image_collection, chunk_id,
        chunk_size_time, chunk_size_x, chunk_size_y,
        db
):
    logging.info("MERGE | Main | Writing chunks...")
    # consumed_message = json.loads(message)
    # task_id = consumed_message["task_id"],
    # chunk_id = consumed_message["chunk_id"],
    # is_empty = consumed_message["is_empty"],
    # files_dest = consumed_message["files_dest"],
    # output_image_collection = consumed_message["output_image_collection"],
    # chunk_size_time = consumed_message["chunk_size_time"]
    # chunk_size_x = consumed_message["chunk_size_x"]
    # chunk_size_y = consumed_message["chunk_size_y"]
    chunk_path = f'{files_dest}/{chunk_id}.nc'
    result_path = f'{files_dest}/result.nc'
    # if not os.path.exists(chunk_path) and os.path.exists(result_path):
    #     # if nc file for the chunk is not ready, retry, sending the message again
    #     message_total_chunks = dict(
    #         task_id=task_id,
    #         chunk_id=chunk_id,
    #         output_image_collection=output_image_collection,
    #         chunks_name="",
    #         chunk_size_time=chunk_size_time,
    #         chunk_size_x=chunk_size_x,
    #         chunk_size_y=chunk_size_y,
    #         files_dest=files_dest,
    #         total_chunks=10,
    #         empty_chunks=0,
    #         state=1,  # DONE -> Ready to merge
    #     )
    #     message_json_total_chunks = json.dumps(message_total_chunks)
    #     logging.info(f"RETRY MESSAGE chunk_id {chunk_id}")
    #     redis_access.redis_queue_push(config, db, message_json_total_chunks)
    # else:
    not_chunks_in_process = not are_chunks_in_progress(files_dest)
    result_file_ready = os.path.exists(result_path)
    if not_chunks_in_process and not result_file_ready:
        logging.info(f"MERGE | Merge chunks | Start ...")
        cube = gcp.create_image_collection_cube(output_image_collection, chunk_size_time, chunk_size_x, chunk_size_y)
        gcp_merge(cube, files_dest)
        # Create tag for ending process
        end_time = time.time()
        end_dt = datetime.datetime.fromtimestamp(end_time)
        open(f"{files_dest}/{task_id}_{end_dt.strftime('%Y-%m-%d %H:%M:%S')}.END", 'a').close()
        logging.info(f"MERGE | Merge chunks | End.")
    elif not_chunks_in_process and result_file_ready:
        logging.info(f"MERGE | Nothing: Result file ready and NO chunks in process | End.")
    else:
        # if nc file for the chunk is not ready, retry, sending the message again
        message_total_chunks = dict(
            task_id=task_id,
            chunk_id=chunk_id,
            output_image_collection=output_image_collection,
            chunks_name="",
            chunk_size_time=chunk_size_time,
            chunk_size_x=chunk_size_x,
            chunk_size_y=chunk_size_y,
            files_dest=files_dest,
            total_chunks=10,
            empty_chunks=0,
            state=1,  # DONE -> Ready to merge
        )
        message_json_total_chunks = json.dumps(message_total_chunks)
        logging.info(f"RETRY MESSAGE chunk_id {chunk_id}")
        redis_access.redis_queue_push(config, db, message_json_total_chunks)


def merge_chunks_processed(message_first):
    logging.info("Consumer | Merge | Writing chunks...")
    files_dest = message_first['files_dest']
    task_id = message_first["task_id"]
    output_image_collection = message_first['output_image_collection']
    chunk_size_time = message_first['chunk_size_time']
    chunk_size_x = message_first['chunk_size_x']
    chunk_size_y = message_first['chunk_size_y']
    cube = gcp.create_image_collection_cube(output_image_collection, chunk_size_time, chunk_size_x, chunk_size_y)

    while True:
        if not are_chunks_in_progress(files_dest):
            logging.info(f"Consumer | Merge chunks | Start ...")
            gcp_merge(cube, files_dest)
            # Create tag for ending process
            end_time = time.time()
            end_dt = datetime.datetime.fromtimestamp(end_time)
            open(f"{files_dest}/{task_id}_{end_dt.strftime('%Y-%m-%d %H:%M:%S')}.END", 'a').close()
            logging.info(f"Consumer | Merge chunks | End.")
            break

#
# def check_to_merge_chunks_processed(message_chunk):
#     logging.info("Consumer | Merge | Writing chunks...")
#     files_dest = message_chunk['files_dest']
#     task_id = message_chunk["task_id"]
#     output_image_collection = message_chunk['output_image_collection']
#     chunk_size_time = message_chunk['chunk_size_time']
#     chunk_size_x = message_chunk['chunk_size_x']
#     chunk_size_y = message_chunk['chunk_size_y']
#     cube = gcp.create_image_collection_cube(output_image_collection, chunk_size_time, chunk_size_x, chunk_size_y)
#
#     # while True:
#         if not are_chunks_in_progress(files_dest):
#             logging.info(f"Merge chunks | Start ...")
#             gcp_merge(cube, files_dest)
#             # Create tag for ending process
#             end_time = time.time()
#             end_dt = datetime.datetime.fromtimestamp(end_time)
#             open(f"{files_dest}/{task_id}_{end_dt.strftime('%Y-%m-%d %H:%M:%S')}.END", 'a').close()
#             logging.info(f"Merge chunks | End.")
#         else:
#             logging.info(f"Merge chunks | Processing still chunks ...")
