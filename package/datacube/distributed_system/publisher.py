import argparse

from datacube import start_task

if __name__ == '__main__':
    """
    Consumes items from the Redis queue.
    """
    # Arguments
    parser = argparse.ArgumentParser(description='Program to produce messages.')
    parser.add_argument("-cs", "--size", default="64", help="Size of chunk")
    args = parser.parse_args()
    chunk_size = int(args.size)

    start_task(
        chunk_size=chunk_size,
        data_source="/opt/gdalcubes/Python/L8_Amazon_mini",
        formats_source="/opt/gdalcubes/formats/L8_SR.json",
        data_output="",
        distributed_system=True
    )
