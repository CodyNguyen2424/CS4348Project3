import sys
import csv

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

    if root_id == 0:
        return next_block_id == 1

    try:
        return validate_tree(index_file, root_id, next_block_id)
    except (ValueError, OverflowError):
        return False


def validate_tree(index_file, root_id, next_block_id):
    stack = [(root_id, 0, -1, MAX_UINT64 + 1, 0)]
    visited = set()
    leaf_depth = None

    while stack:
        block_id, parent_id, lower_key, upper_key, depth = stack.pop()

        if block_id < 1 or block_id >= next_block_id:
            return False

        if block_id in visited:
            return False

        visited.add(block_id)
        node = read_node(index_file, block_id)

        if node.parent_id != parent_id:
            return False

        minimum_keys = 1 if block_id == root_id else MIN_DEGREE - 1
        if node.num_keys < minimum_keys or node.num_keys > MAX_KEYS:
            return False

        previous_key = lower_key
        for i in range(node.num_keys):
            if node.keys[i] <= previous_key or node.keys[i] >= upper_key:
                return False
            previous_key = node.keys[i]

        if node.children[0] == 0:
            for i in range(node.num_keys + 1):
                if node.children[i] != 0:
                    return False

            if leaf_depth is None:
                leaf_depth = depth
            elif depth != leaf_depth:
                return False
        else:
            for i in range(node.num_keys + 1):
                child_id = node.children[i]

                if child_id < 1 or child_id >= next_block_id:
                    return False

                child_lower = lower_key
                child_upper = upper_key

                if i > 0:
                    child_lower = node.keys[i - 1]
                if i < node.num_keys:
                    child_upper = node.keys[i]

                stack.append((child_id, block_id, child_lower,
                              child_upper, depth + 1))

        del node

    return len(visited) == next_block_id - 1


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


def find_position(node, key):
    position = 0

    while position < node.num_keys and node.keys[position] < key:
        position += 1

    return position


def insert_into_leaf(node, key, value):
    position = find_position(node, key)

    if position < node.num_keys and node.keys[position] == key:
        raise ValueError("Key already exists")

    if node.num_keys == MAX_KEYS:
        raise ValueError("Node is full")

    # shift keys and values together
    for i in range(node.num_keys, position, -1):
        node.keys[i] = node.keys[i - 1]
        node.values[i] = node.values[i - 1]

    node.keys[position] = key
    node.values[position] = value
    node.num_keys += 1


def update_parent(index_file, block_id, parent_id):
    child = read_node(index_file, block_id)
    child.parent_id = parent_id
    write_node(index_file, child)


def split_child(index_file, parent_id, position):
    parent = read_node(index_file, parent_id)
    child = read_node(index_file, parent.children[position])
    sibling = allocate_node(index_file, parent_id)

    middle = MIN_DEGREE - 1
    middle_key = child.keys[middle]
    middle_value = child.values[middle]

    sibling.num_keys = middle
    child.parent_id = parent_id

    # move right half into new sibling
    for i in range(middle):
        old_position = i + MIN_DEGREE
        sibling.keys[i] = child.keys[old_position]
        sibling.values[i] = child.values[old_position]

        child.keys[old_position] = 0
        child.values[old_position] = 0

    child.keys[middle] = 0
    child.values[middle] = 0
    child.num_keys = middle

    moved_children = []

    for i in range(MIN_DEGREE):
        old_position = i + MIN_DEGREE
        sibling.children[i] = child.children[old_position]
        child.children[old_position] = 0

        if sibling.children[i] != 0:
            moved_children.append(sibling.children[i])

    # make room for promoted pair
    for i in range(parent.num_keys, position, -1):
        parent.keys[i] = parent.keys[i - 1]
        parent.values[i] = parent.values[i - 1]

    for i in range(parent.num_keys + 1, position + 1, -1):
        parent.children[i] = parent.children[i - 1]

    parent.keys[position] = middle_key
    parent.values[position] = middle_value
    parent.children[position + 1] = sibling.block_id
    parent.num_keys += 1

    write_node(index_file, child)
    write_node(index_file, sibling)
    write_node(index_file, parent)

    sibling_id = sibling.block_id

    # release all three before reading moved children
    del parent
    del child
    del sibling

    for child_id in moved_children:
        update_parent(index_file, child_id, sibling_id)


def split_root(index_file, root_id):
    new_root = allocate_node(index_file)
    new_root.children[0] = root_id
    new_root_id = new_root.block_id

    write_node(index_file, new_root)
    del new_root

    split_child(index_file, new_root_id, 0)

    old_root_id, next_block_id = read_header(index_file)
    write_header(index_file, new_root_id, next_block_id)

    return new_root_id


def insert_non_full(index_file, block_id, key, value):
    while True:
        node = read_node(index_file, block_id)
        position = find_position(node, key)

        if node.children[0] == 0:
            insert_into_leaf(node, key, value)
            write_node(index_file, node)
            return

        child_id = node.children[position]
        child = read_node(index_file, child_id)

        if child.num_keys == MAX_KEYS:
            # split before descending
            del child
            del node
            split_child(index_file, block_id, position)

            node = read_node(index_file, block_id)
            position = find_position(node, key)
            child_id = node.children[position]
        else:
            del child

        block_id = child_id
        del node


def insert(index_file, key, value):
    root_id, next_block_id = read_header(index_file)

    # reject duplicates before changing any blocks
    if search(index_file, key) is not None:
        raise ValueError("Key already exists")

    if root_id == 0:
        root = allocate_node(index_file)
        insert_into_leaf(root, key, value)
        write_node(index_file, root)
        write_header(index_file, root.block_id, next_block_id + 1)
        return

    root = read_node(index_file, root_id)
    root_is_full = root.num_keys == MAX_KEYS
    del root

    if root_is_full:
        root_id = split_root(index_file, root_id)

    insert_non_full(index_file, root_id, key, value)


def search(index_file, key):
    block_id, next_block_id = read_header(index_file)
    visited = 0

    while block_id != 0:
        if block_id >= next_block_id or visited >= next_block_id - 1:
            raise ValueError("Invalid child pointer")

        node = read_node(index_file, block_id)
        position = find_position(node, key)

        if position < node.num_keys and node.keys[position] == key:
            return node.values[position]

        block_id = node.children[position]
        visited += 1
        del node

    return None


def traverse(index_file):
    root_id, next_block_id = read_header(index_file)

    if root_id == 0:
        return

    # stack keeps block IDs and positions only
    stack = [(root_id, 0)]
    visited = 0

    while stack:
        block_id, step = stack.pop()

        if block_id < 1 or block_id >= next_block_id:
            raise ValueError("Invalid child pointer")

        if step == 0:
            visited += 1
            if visited >= next_block_id:
                raise ValueError("Invalid tree structure")

        node = read_node(index_file, block_id)
        position = step // 2

        if step < node.num_keys * 2:
            stack.append((block_id, step + 1))

        # alternate between child pointers and key/value pairs
        if step % 2 == 0:
            child_id = node.children[position]
            del node

            if child_id != 0:
                stack.append((child_id, 0))
        else:
            key = node.keys[position]
            value = node.values[position]
            del node
            yield key, value


def validate_integer(argument):
    argument = argument.strip()

    if argument.startswith("-"):
        raise ValueError("Integer must fit in an unsigned 64-bit value")

    if argument.startswith("+"):
        argument = argument[1:]

    if not argument or not argument.isascii() or not argument.isdigit():
        raise ValueError("Key and value must be integers")

    argument = argument.lstrip("0") or "0"
    if len(argument) > len(str(MAX_UINT64)):
        raise ValueError("Integer must fit in an unsigned 64-bit value")

    number = int(argument)
    if number > MAX_UINT64:
        raise ValueError("Integer must fit in an unsigned 64-bit value")

    return number


def handle_create(filename):
    create_index(filename)
    print("Created index:", filename)


def handle_insert(index_file, key, value):
    insert(index_file, key, value)
    print(f"Inserted: {key},{value}")


def handle_search(index_file, key):
    value = search(index_file, key)

    # zero is also a valid value
    if value is None:
        raise ValueError("Key not found")

    print(f"{key},{value}")


def handle_load(index_file, csv_filename):
    loaded_count = 0

    with open(csv_filename, "r", newline="", encoding="utf-8") as csv_file:
        reader = csv.reader(csv_file, strict=True)

        for pair in reader:
            try:
                if len(pair) != 2:
                    raise ValueError("Expected one key and one value")

                key = validate_integer(pair[0])
                value = validate_integer(pair[1])
                insert(index_file, key, value)
            except ValueError as error:
                raise ValueError(f"CSV line {reader.line_num}: {error}")

            loaded_count += 1

    print("Loaded pairs:", loaded_count)


def handle_print(index_file):
    for key, value in traverse(index_file):
        print(f"{key},{value}")


def handle_extract(index_file, output_filename):
    # x protects existing output files
    with open(output_filename, "x", newline="", encoding="utf-8") as output_file:
        writer = csv.writer(output_file, lineterminator="\n")

        for key, value in traverse(index_file):
            writer.writerow([key, value])

    print("Extracted pairs to:", output_filename)


def show_usage():
    print("Usage:")
    print("python3 main.py create <index_file>")
    print("python3 main.py insert <index_file> <key> <value>")
    print("python3 main.py search <index_file> <key>")
    print("python3 main.py load <index_file> <csv_file>")
    print("python3 main.py print <index_file>")
    print("python3 main.py extract <index_file> <output_file>")


def main():
    arguments = sys.argv

    if len(arguments) < 2:
        show_usage()
        return 1

    command = arguments[1]

    if command == "create":
        expected_count = 3
    elif command == "insert":
        expected_count = 5
    elif command in ("search", "load", "extract"):
        expected_count = 4
    elif command == "print":
        expected_count = 3
    else:
        print("Error: Invalid command", file=sys.stderr)
        show_usage()
        return 1

    if len(arguments) != expected_count:
        print("Error: Incorrect number of arguments", file=sys.stderr)
        show_usage()
        return 1

    filename = arguments[2]

    try:
        if command == "create":
            handle_create(filename)
        else:
            mode = "r+b" if command in ("insert", "load") else "rb"

            with open(filename, mode) as index_file:
                if not validate_index(index_file):
                    raise ValueError("Invalid index file")

                if command == "insert":
                    key = validate_integer(arguments[3])
                    value = validate_integer(arguments[4])
                    handle_insert(index_file, key, value)
                elif command == "search":
                    key = validate_integer(arguments[3])
                    handle_search(index_file, key)
                elif command == "load":
                    handle_load(index_file, arguments[3])
                elif command == "print":
                    handle_print(index_file)
                elif command == "extract":
                    handle_extract(index_file, arguments[3])

    except FileExistsError:
        if command == "extract":
            print("Error: Output file already exists", file=sys.stderr)
        else:
            print("Error: Index file already exists", file=sys.stderr)
        return 1
    except FileNotFoundError as error:
        if command == "load" and error.filename == arguments[3]:
            print("Error: CSV file not found", file=sys.stderr)
        elif command == "extract" and error.filename == arguments[3]:
            print("Error: Output path not found", file=sys.stderr)
        else:
            print("Error: Index file or path not found", file=sys.stderr)
        return 1
    except (OSError, ValueError, OverflowError, csv.Error) as error:
        print("Error:", error, file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
