import random
import time


def random_sleep(min_s, max_s):
    time.sleep(random.uniform(min_s, max_s))
