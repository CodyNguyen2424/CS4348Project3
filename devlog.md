# 12-3-2026 8:20pm - Session 1 Start
I will be using python for Project 3.
I plan to implement the program in one file, main.py.
I have started by reviewing the project instructions, specifications, and grading rubric.
It looks like I will be creating a command-line program that uses a B-Tree to store and manage key/value pairs in a binary index file. 
The program will have six commands: create, insert, search, load, print, and extract.

For this session, I plan to focus on the binary file.
I will be implementing functions for converting integers to and from bytes, creating index files, managing the header, reading and writing nodes, and allocating new blocks.

# 12-3-2026 11:12pm - Session 1 End
I created the Node class, and implemented functions for converting integers to and from bytes. 
I also implemented functions for creating and validating index files, reading and writing headers, reading and writing nodes, and allocating new blocks.

There were some bugs while working with the binary file.
One of them was calculating the correct byte offsets when reading and writing nodes. 
I had to review the node structure in the project specifications to make sure each field was being accessed at the correct location. 
I also needed to account for each integer taking up 8 bytes and each block taking up 512 bytes.

Another problem I had was forgetting to add padding when writing the header and nodes. 
The header only contains 24 bytes of information, while each node contains 488 bytes. 
Since both must occupy exactly 512 bytes, I fixed this by filling the remaining space with zero bytes.
I also forgot to increment the next block ID when allocating a new node. 
This caused newly allocated nodes to overwrite existing ones. 
I fixed this by updating the header after writing each new node.
I also added a check for the file size to make sure each block occupies exactly 512 bytes.

Next I will probably start working on basic B-Tree operations.