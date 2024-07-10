import logging

from datacube import process_message
from datacube.datacube_redis import config
from datacube.datacube_redis.redis_module import redis_access
from datacube.datacube_redis.redis_module import RedisLock

if __name__ == '__main__':
    """
    Consumes items from the Redis queue.
    """

    logging.info(f"Redis | Start.")
    # connect to Redis
    db = redis_access.redis_db(config)
    lock = RedisLock(db, 'my_resource_lock')

    while True:
        message_json = redis_access.redis_queue_pop(config, db)  # this blocks until an item is received
        process_message(message_json, True, db, lock)
