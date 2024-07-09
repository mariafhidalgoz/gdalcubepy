import datetime
import json
import logging
import os
import time
import uuid
from pathlib import Path

from datacube.datacube_redis import config
from datacube.datacube_redis.redis_module import redis_access
from gdalcubepy import gdalcubes as gc

logging.basicConfig(level=logging.INFO)


def utils_log_times(start_time, end_time):
    start_dt = datetime.datetime.fromtimestamp(start_time)
    end_dt = datetime.datetime.fromtimestamp(end_time)
    logging.info(f"Publisher | --- Time: {end_time - start_time} seconds. "
                 f"Start: {start_dt.strftime('%Y-%m-%d %H:%M:%S')}. "
                 f"End: {end_dt.strftime('%Y-%m-%d %H:%M:%S')} ---")


def gcp_create_image_collection(files_src, output_image_collection, data_format) -> None:
    logging.info("Publisher | Image Collection | Start ...")
    start_time = time.time()
    gc.create_image_collection(files_src, output_image_collection, data_format)
    end_time = time.time()
    utils_log_times(start_time, end_time)
    logging.info("Publisher | Image Collection | End.")


def gcp_create_cube(output_image_collection, chunk_size_time, chunk_size_x, chunk_size_y):
    logging.info(f"Publisher | Cube | Start ...")
    start_time = time.time()
    cube = gc.create_image_collection_cube(output_image_collection, chunk_size_time, chunk_size_x, chunk_size_y)
    end_time = time.time()
    utils_log_times(start_time, end_time)
    logging.info(f"Publisher | Cube | End.")
    return cube


def get_chunks_with_data(cube, total_chunks) -> list:
    logging.info(f"Publisher | Get Chunks with Data | Start ...")
    start_time = time.time()
    chunks_with_data = []
    for chunk_id in range(total_chunks):
        is_chunk_empty = gc.is_chunk_empty(cube, chunk_id)
        # logging.info(f"Publisher | Chunk Id {chunk_id} is empty? -> {is_chunk_empty}.")
        # print(f"Publisher | Chunk Id {chunk_id} is empty? -> {is_chunk_empty}.")
        if not is_chunk_empty:
            chunks_with_data.append(chunk_id)
    end_time = time.time()
    utils_log_times(start_time, end_time)
    logging.info(f"Publisher | Get Chunks with Data | End.")
    return chunks_with_data


# data_source = "/Users/maria/GitHub/gdalcubepy/Data/file_list.txt"
# formats_source = "/Users/maria/GitHub/gdalcubepy/formats/L8_SR.json"
# data_output = "/Users/maria/GitHub/gdalcubepy"
# datacube.start_task(chunk_size_time=16, chunk_size_x=1000, chunk_size_y=1000, data_source = "/Users/maria/GitHub/gdalcubepy/Data/file_list.txt", formats_source = "/Users/maria/GitHub/gdalcubepy/formats/L8_SR.json", data_output = "/Users/maria/GitHub/gdalcubepy")
def start_task(
        chunk_size_time=16,
        chunk_size_x=64,
        chunk_size_y=64,
        chunks_name="",
        data_source: str = None,
        formats_source: str = None,
        data_output: str = None,
        distributed_system: bool = False,
):
    if distributed_system:
        db = redis_access.redis_db(config=config)

    # Current path.
    os.chdir('..')  # Current direcotry is /gdalcubepy. We move up to set the root dir. This works for kubernetes containers. We need to ensure the same shared dir for workers and producers, which is /tmp, this was setted in pvc.
    current_path = os.getcwd()
    logging.info(f"Producer | Main | PWD/current_path: {current_path}")

    # Define task id.
    task_id = str(uuid.uuid4())
    logging.info(f"Producer | Main | task_id: {task_id}")

    # Data source to be processed.
    # It can be a File list or Files folder.
    if data_source:
        files_src = data_source
    else:
        files_src = f"{current_path}/Data/file_list.txt"
    logging.info(f"Producer | Main | files_src {files_src}")

    # Destination folder.
    if data_output:
        temp_folder = data_output
    else:
        temp_folder = current_path
    # Creating a unique temporary directory for processing a set of data.
    # The folder name will be the task UUID.
    # files_dest = f"/tmp/{task_id}"
    files_dest = f"{temp_folder}/tmp/{task_id}"
    Path(files_dest).mkdir(parents=True, exist_ok=True)
    logging.info(f"Producer | Main | files_dest {files_dest}")

    # Create tag for starting process
    start_time = time.time()
    start_dt = datetime.datetime.fromtimestamp(start_time)
    open(f"{files_dest}/{task_id}_{start_dt.strftime('%Y-%m-%d %H:%M:%S')}.START", 'a').close()

    if formats_source:
        data_format = formats_source
    else:
        data_format = f"{current_path}/formats/L8_SR.json"
    logging.info(f"Producer | Main | data_format {data_format}")

    # 1. Start process by creating an image collection from file/folder and then create the cube

    # Create Image Collection from file
    # For distributed system, this output should be in a volumen folder
    output_image_collection = f"{files_dest}/image_collection.db"
    gcp_create_image_collection(files_src, output_image_collection, data_format)
    # gc.create_image_collection(files_src, output_image_collection, data_format)
    # gc.create_image_collection("file_list.txt", "new_image_collection.db", "L8_SR.json")

    # Create cube
    cube = gcp_create_cube(output_image_collection, chunk_size_time, chunk_size_x, chunk_size_y)
    # cube = gc.create_image_collection_cube(output_image_collection, chunk_size_time, chunk_size_x, chunk_size_y)

    # Total chunks in a cube
    total_chunks = gc.total_chunks(cube)
    logging.info(f"Producer | Main | Total chunks {total_chunks}")

    # 2. Publish a message to write each chunk

    # Check chunks with data
    # chunks_with_data = get_chunks_with_data(cube, total_chunks)
    # logging.info(f"Producer | Main | Total chunks with data {len(chunks_with_data)}.")

    list_messages = []
    # Publish messages
    start_time = time.time()
    for chunk_id in range(total_chunks):
        message = dict(
            task_id=task_id,
            chunk_id=chunk_id,
            output_image_collection=output_image_collection,
            chunks_name=chunks_name,
            chunk_size_time=chunk_size_time,
            chunk_size_x=chunk_size_x,
            chunk_size_y=chunk_size_y,
            files_dest=files_dest,
            total_chunks=total_chunks,
            empty_chunks=0,
            state=0,  # PROCESS
            # output_image_collection=output_image_collection,
            # cube=cube,
        )

        list_messages.append(message)

        # Send message to kafka topic
        message_json = json.dumps(message)

        # Create tag for chunk, indicates the process for this chunk has started
        open(f"{files_dest}/{task_id}_{chunk_id}.PROCESS", 'a').close()

        # push to redis queue
        logging.info(f'Pushing message number (id: {chunk_id}): message={message_json}')
        if distributed_system:
            redis_access.redis_queue_push(config, db, message_json)

    end_time = time.time()
    utils_log_times(start_time, end_time)
    logging.info(f"Producer | Main | Done processing.")

    return list_messages
