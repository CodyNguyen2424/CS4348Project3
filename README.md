# CS4348Project3

## Project Description

This project is a command-line program written in Python that uses a B-Tree to store and manage key/value pairs in a binary index file. The B-Tree has a minimum degree of 10. Each node can hold up to 19 key/value pairs and 20 child pointers. The index file uses 512-byte blocks and stores integers as unsigned 8-byte values in big-endian byte order. Nodes are read from and written to disk as needed to stay within the three-node memory restriction.

## Files

- `main.py`: Contains the entire program, including binary file management, B-Tree operations, validation, and command-line processing.
- `devlog.md`: Contains the development log for all project sessions.
- `README.md`: Describes the project and explains how to run the program.

## Running the Program

Python 3.7 or newer is required. I am using Python 3.14.4. No external libraries or compilation are needed. Run the following commands from the repository directory.

### Create

Creates a new index file.

```bash
python3 main.py create test.idx
```

### Insert

Inserts a key/value pair into an existing index file.

```bash
python3 main.py insert test.idx 15 100
```

### Search

Searches for a key and prints its key/value pair if found.

```bash
python3 main.py search test.idx 15
```

### Load

Reads key/value pairs from a CSV file and inserts them into an existing index file.

```bash
python3 main.py load test.idx input.csv
```

An example of input.csv (no header):

```csv
30,300
10,100
20,200
```

### Print

Prints all key/value pairs in ascending key order.

```bash
python3 main.py print test.idx
```

### Extract

Writes all key/value pairs to a new CSV file in ascending key order.

```bash
python3 main.py extract test.idx output.csv
```

## Notes

Keys and values must be unsigned integers between 0 and 18446744073709551615. Duplicate keys are rejected. The create and extract commands will not overwrite existing files. If loading a CSV file stops because of an invalid or duplicate entry, previously inserted pairs remain in the index file.
