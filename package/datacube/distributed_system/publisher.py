import argparse

from datacube import start_task

if __name__ == '__main__':
    """
    Consumes items from the Redis queue.
    """
    # Arguments
    parser = argparse.ArgumentParser(description='Program to produce messages.')
    parser.add_argument("-ct", "--size_time", default="16", help="Chunk size time")
    parser.add_argument("-cs", "--size_x", default="64", help="Chunk size X")
    parser.add_argument("-cs", "--size_y", default="64", help="Chunk size Y")
    args = parser.parse_args()
    chunk_size_time = int(args.size_time)
    chunk_size_x = int(args.size_x)
    chunk_size_y = int(args.size_y)

    start_task(
        chunk_size_time=chunk_size_time,
        chunk_size_x=chunk_size_x,
        chunk_size_y=chunk_size_y,
        data_source="/opt/gdalcubes/Python/L8_Amazon_mini",
        formats_source="/opt/gdalcubes/formats/L8_SR.json",
        data_output="",
        distributed_system=True
    )
