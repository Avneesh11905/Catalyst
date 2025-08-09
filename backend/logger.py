import logging

ml_logger = logging.getLogger('ml').setLevel(logging.INFO)
user_logger = logging.getLogger('user').setLevel(logging.INFO)


class CustomMLHandler(logging.StreamHandler):
    def __init__(self,db):
        super().__init__()
        self.db = db
    def emit(self, record):
        if record:
            pass

class CustomUserHandler(logging.StreamHandler):
    def __init__(self,db):
        super().__init__()
        self.db = db
    def emit(self, record):
        if record:
            pass