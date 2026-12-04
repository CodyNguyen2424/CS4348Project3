# index file constants
BLOCK_SIZE = 512
MAGIC_NUMBER = b"4348PRJ3"
MIN_DEGREE = 10
MAX_KEYS = 2 * MIN_DEGREE - 1
MAX_CHILDREN = 2 * MIN_DEGREE
INTEGER_SIZE = 8
MAX_UINT64 = 2**64 - 1


class Node:
    def __init__(self, block_id, parent_id=0):
        self.block_id = block_id
        self.parent_id = parent_id
        self.num_keys = 0
        self.keys = [0] * MAX_KEYS
        self.values = [0] * MAX_KEYS
        self.children = [0] * MAX_CHILDREN


def int_to_bytes(number):
    return number.to_bytes(INTEGER_SIZE, "big")


def bytes_to_int(number_bytes):
    if len(number_bytes) != INTEGER_SIZE:
        raise ValueError("Incomplete integer")

    return int.from_bytes(number_bytes, "big")


def create_index(filename):
    # xb prevents overwriting an existing file
    with open(filename, "xb") as index_file:
        write_header(index_file, 0, 1)


def read_header(index_file):
    index_file.seek(0)
    header_bytes = index_file.read(BLOCK_SIZE)

    if len(header_bytes) != BLOCK_SIZE:
        raise ValueError("Incomplete index header")

    if header_bytes[:8] != MAGIC_NUMBER:
        raise ValueError("Invalid magic number")

    root_id = bytes_to_int(header_bytes[8:16])
    next_block_id = bytes_to_int(header_bytes[16:24])

    return root_id, next_block_id


def write_header(index_file, root_id, next_block_id):
    header_bytes = MAGIC_NUMBER
    header_bytes += int_to_bytes(root_id)
    header_bytes += int_to_bytes(next_block_id)

    # pad to one full block
    header_bytes += bytes(BLOCK_SIZE - len(header_bytes))

    index_file.seek(0)
    index_file.write(header_bytes)
    index_file.flush()


def validate_index(index_file):
    try:
        root_id, next_block_id = read_header(index_file)
    except ValueError:
        return False

    index_file.seek(0, 2)
    file_size = index_file.tell()

    if next_block_id < 1 or root_id >= next_block_id:
        return False

    if file_size != next_block_id * BLOCK_SIZE:
        return False

    return True


def read_node(index_file, block_id):
    if block_id < 1:
        raise ValueError("Invalid node block ID")

    index_file.seek(block_id * BLOCK_SIZE)
    node_bytes = index_file.read(BLOCK_SIZE)

    if len(node_bytes) != BLOCK_SIZE:
        raise ValueError("Incomplete or missing node")

    stored_id = bytes_to_int(node_bytes[0:8])
    parent_id = bytes_to_int(node_bytes[8:16])
    num_keys = bytes_to_int(node_bytes[16:24])

    if stored_id != block_id or num_keys > MAX_KEYS:
        raise ValueError("Invalid node information")

    node = Node(stored_id, parent_id)
    node.num_keys = num_keys
    offset = 24

    # read arrays in disk order
    for i in range(MAX_KEYS):
        node.keys[i] = bytes_to_int(
            node_bytes[offset:offset + INTEGER_SIZE]
        )
        offset += INTEGER_SIZE

    for i in range(MAX_KEYS):
        node.values[i] = bytes_to_int(
            node_bytes[offset:offset + INTEGER_SIZE]
        )
        offset += INTEGER_SIZE

    for i in range(MAX_CHILDREN):
        node.children[i] = bytes_to_int(
            node_bytes[offset:offset + INTEGER_SIZE]
        )
        offset += INTEGER_SIZE

    return node


def write_node(index_file, node):
    if node.block_id < 1 or not 0 <= node.num_keys <= MAX_KEYS:
        raise ValueError("Invalid node information")

    if len(node.keys) != MAX_KEYS or len(node.values) != MAX_KEYS:
        raise ValueError("Invalid key or value array length")

    if len(node.children) != MAX_CHILDREN:
        raise ValueError("Invalid child array length")

    node_bytes = int_to_bytes(node.block_id)
    node_bytes += int_to_bytes(node.parent_id)
    node_bytes += int_to_bytes(node.num_keys)

    for key in node.keys:
        node_bytes += int_to_bytes(key)

    for value in node.values:
        node_bytes += int_to_bytes(value)

    for child_id in node.children:
        node_bytes += int_to_bytes(child_id)

    # keep unused space inside each block
    node_bytes += bytes(BLOCK_SIZE - len(node_bytes))

    index_file.seek(node.block_id * BLOCK_SIZE)
    index_file.write(node_bytes)
    index_file.flush()


def allocate_node(index_file, parent_id=0):
    root_id, next_block_id = read_header(index_file)
    new_node = Node(next_block_id, parent_id)

    write_node(index_file, new_node)
    write_header(index_file, root_id, next_block_id + 1)

    return new_node

# session 1 testing
if __name__ == "__main__":
    print("Testing index creation")
    create_index("test.idx")

    with open("test.idx", "r+b") as index_file:
        print("Valid index:", validate_index(index_file))
        print("Initial header:", read_header(index_file))

        print("\nTesting node allocation")
        root = allocate_node(index_file)

        print("Block ID:", root.block_id)
        print("Parent ID:", root.parent_id)

        print("\nTesting node storage")
        root.num_keys = 2
        root.keys[0] = 15
        root.values[0] = 100
        root.keys[1] = 25
        root.values[1] = 200

        write_node(index_file, root)
        write_header(index_file, root.block_id, 2)

        print("Updated header:", read_header(index_file))

    print("\nTesting node retrieval")

    with open("test.idx", "rb") as index_file:
        saved_node = read_node(index_file, 1)

        print("Block ID:", saved_node.block_id)
        print("Parent ID:", saved_node.parent_id)
        print("Number of keys:", saved_node.num_keys)
        print("Keys:", saved_node.keys[:saved_node.num_keys])
        print("Values:", saved_node.values[:saved_node.num_keys])

        index_file.seek(0, 2)
        print("File size:", index_file.tell(), "bytes")

        print("\nValid index:", validate_index(index_file))