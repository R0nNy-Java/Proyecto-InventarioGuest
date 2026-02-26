import uuid
def new_id(prefix=""):
    return prefix + uuid.uuid4().hex[:8]
