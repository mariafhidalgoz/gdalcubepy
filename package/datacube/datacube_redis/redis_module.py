"""
Redis module

Helper module to
    - Access redis db
    - pull from a redis queue
    - push to a redis queue
"""
import time
import uuid

import redis


class redis_access:

    @staticmethod
    def redis_db(config):
        # db = redis.Redis(
        #     host        = config.redis_host,
        #     port        = config.redis_port,
        #     db          = config.redis_db,
        #     password    = config.redis_password
        # )
        db = redis.StrictRedis(host=config.redis_host)
        # query access
        db.ping()
        return db

    @staticmethod
    def redis_queue_push(config, db, message):
        """push to tail of the queue (left of list)"""
        db.lpush(config.redis_queue_name, message)

    @staticmethod
    def redis_queue_pop(config, db):
        """
        pop from head of the queue (right of list)
        the `b` in `brpop` indicates this is a blocking call (waits until an item becomes available).
        """
        _, message_json = db.brpop(config.redis_queue_name)
        return message_json


class RedisLock:
    def __init__(self, redis_client, lock_name, lock_timeout=10):
        self.redis_client = redis_client
        self.lock_name = lock_name
        self.lock_timeout = lock_timeout
        self.lock_value = str(uuid.uuid4())

    def acquire_lock(self):
        while True:
            if self.redis_client.set(self.lock_name, self.lock_value, nx=True, ex=self.lock_timeout):
                return True
            time.sleep(0.1)

    def release_lock(self):
        lock_value_in_redis = self.redis_client.get(self.lock_name)
        if lock_value_in_redis and lock_value_in_redis.decode('utf-8') == self.lock_value:
            self.redis_client.delete(self.lock_name)
            return True
        return False
