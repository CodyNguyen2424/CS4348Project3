# 12-3-2026 8:20pm - Session 1 Start
I will be using python for Project 3.
I plan to implement the program in one file, main.py.
I have started by reviewing the project instructions, specifications, and grading rubric.
It looks like I will be creating a command-line program that uses a B-Tree to store and manage key/value pairs in a binary index file. 
The program will have 6 commands: create, insert, search, load, print, and extract.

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

# 12-4-2026 11:33am - Session 2 Start
I now have the necessary file management functions.
I am going to start implementing the actual B-Tree operations.
I will be adding the create, insert, and search commands.
When inserting into an empty B-Tree, I will allocate a root node and update the root ID in the header. 
I also will make sure that keys remain in sorted order and that their corresponding values stay in the correct positions.
For searching, I plan to compare the requested key against the keys stored in a node and return its corresponding value if found.

For now, I will limit insertion to a single root node with a maximum of 19 key/value pairs. 
I think it makes more sense to get basic insertion and search working correctly before introducing node splitting and multiple levels.

# 12-4-2026 2:05pm - Session 2 End
I added command-line argument processing. 
I also implemented the create, insert, and search commands, along with basic validation for invalid arguments, files, and unsigned integers.

There were some problems while implementing insertion.
One of them was shifting keys without shifting their corresponding values.
This caused keys to become associated with incorrect values. 
I fixed this by shifting both arrays together within the same for-loop.
I also initially shifted entries in the wrong direction, which overwrote existing key/value pairs.
I fixed this by starting at the end of the occupied portion of the arrays and working backward until I reached the correct insertion position.

Another problem I had was forgetting to update the root ID in the header after allocating the first root node.
Even though the node was written to the file, the program would still treat the B-Tree as empty because the root ID remained zero.
I fixed this by updating the header with the newly allocated root's block ID.

The program currently supports insertion and search within a single root node.
I added checks to prevent duplicate keys and insertion into a full node.
Since node splitting has not been implemented yet, the program will return an error if I attempt to insert more than 19 distinct keys.
Later I plan to implement root splitting, child splitting, and insertion across multiple levels. 

# 12-4-2026 5:04pm - Session 3 Start
I have basic insertion and search within a single root node.
The program currently returns an error when attempting to insert into a full node.
I plan to fix this by adding root splitting, child splitting, and insertion across multiple levels.

Since each node can hold a maximum of 19 keys, I will split full nodes by moving the middle key and its corresponding value into the parent node. 
The remaining 18 key/value pairs will be divided evenly between two nodes. 

I plan to split full nodes before descending into them rather than splitting them after insertion. 
I think this will probably make it easier to manage the three-node memory restriction. 

I plan to test insertion with more than 19 keys and eventually with enough keys to create multiple levels.
I want to have a working B-Tree that can grow as more key/value pairs are inserted.

# 12-4-2026 8:51pm - Session 3 End
I implemented root splitting, child splitting, and insertion across multiple levels. 
The program is no longer limited to 19 key/value pairs in a single root node.
I decided to split full nodes before descending into them so that there will always be enough space when inserting into a leaf node.

A problem I had was incorrectly redistributing keys and values when splitting nodes.
I had some trouble determining which array positions should be moved into the new sibling.
I fixed this by promoting the middle key and its corresponding value into the parent node, keeping the first nine pairs in the original node, and moving the last nine pairs into the new sibling.

Another problem I had was incorrectly shifting child pointers when inserting the promoted key into the parent node.
I used incorrect loop boundaries because I did not account for a node having one more child pointer than keys.
I fixed this by using separate for-loops for shifting key/value pairs and child pointers.

I also forgot to update the parent IDs of children that were moved into a new sibling when splitting an internal node.
I created a separate function to update these parent IDs. 

The program now supports insertion and search across multiple levels.
Later I plan to implement B-Tree traversal and the remaining three commands, which are load, print, and extract. 

# 12-4-2026 10:12pm - Session 4 Start
The main B-Tree operations are implemented.
I am going to start working on the remaining three commands, which are load, print, and extract.

For load, I plan to read a CSV file one line at a time, convert each key/value pair into unsigned integers, and use the existing insertion function.
I do not think I need to make many changes to the insertion function since loading a CSV file is essentially performing multiple insertions.

For print and extract commands, I will implement in-order traversal so that key/value pairs are accessed in sorted order.
I plan to use the same traversal function for both commands. 
Print will display the pairs in the terminal, while extract will write them to a CSV file. 
I am thinking of using a stack that stores block IDs and traversal positions rather than actual node objects.
This is to maintain the three-node memory restriction during traversal.

# 12-5-2026 12:51am - Session 4 End
I now have B-Tree traversal and the remaining commands, load, print, and extract.
For load, I used Python's built-in CSV library to read each key/value pair and pass it into the existing insertion function.
I also made it so that the print and extract commands share the same traversal function.

There were a few problems while doing traversal. 
One of them was traversing nodes in the wrong order.
This caused key/value pairs to be displayed out of order.
I fixed this by switching between visiting child pointers and processing key/value pairs. 
I used even numbered traversal steps for child pointers and odd numbered steps for key/value pairs.

Another problem I had was forgetting to process keys stored in the internal nodes.
I had to take into account for the key/value pairs that were promoted into parent nodes during splitting.
I also forgot to visit the last child pointer of each node.
Since a node has one more child pointer than keys, my original traversal boundaries caused the last subtree to be skipped. 
I fixed this by adjusting the traversal boundaries to include the final child pointer.

To maintain the three-node memory restriction, I used a stack,
The stack stores block IDs and traversal positions instead of actual node objects. 
I also made sure that the extract command cannot overwrite an existing file.
All 6 required commands are now in the program. 
For the next session, I plan to focus on testing the entire program.

# 12-5-2026 2:44pm - Session 5 Start
The program has all 6 commands.
Now I plan to focus on testing the entire program and fixing any remaining bugs. 
I don't think I am going to add anything new.

I am going to start by testing each command with valid and invalid inputs.
Some invalid inputs I will look at are incorrect command-line arguments, missing files, duplicate keys, malformed CSV files, and integers outside the unsigned 64-bit range.
I also want to make sure that the program correctly handles empty B-Trees and prevents existing files from being overwritten.
I want to see how large of a CSV file I can run with keys in ascending, descending, and random order.
I want to make sure that the header, block sizes, parent IDs, and child pointers follow the project specifications.

# 12-5-2026 5:50pm - Session 5 End
I tested all 6 commands and checked validation during this session. 
I did not need to make any major changes to the B-Tree insertion, searching, splitting, or traversal functions.

One problem I found was that the original index validation function only checked the header and file size.
An index file could have a valid header and the correct file size but still contain an invalid B-Tree structure. 
I fixed this by adding a separate function called validate_tree(). 
It checks parent IDs, child pointers, key ordering, the number of keys in each node, and whether all leaf nodes are at the same depth.

Another problem was that missing child pointers could cause the print and extract commands to skip entire subtrees without returning an error
I added checks for invalid child pointers and kept track of visited block IDs.

Python's int() function accepted some wrong formats, such as numbers containing underscores.
I added checks to make sure that inputs contain valid decimal digits and fit within the unsigned 64-bit range.

I created thousands of key/value pairs in ascending, descending, and random order. 
This was to check incorrect arguments, malformed CSV files, duplicate keys, corrupted index files, and integer boundaries.
The program retrieved the correct key/value pairs and stayed within the three-node memory restriction.
In the next session I will probably review the project specifications one more time, complete the README, and remove all the unnecessary testing files.

# 12-5-2026 7:25pm - Session 6 Start
I have the 6 commands and fixed the validation problems from the last session.
I plan to review the project specifications and grading rubric one more time to make sure I have not missed any requirements.
I will perform some final tests on all six commands and make sure that the program correctly stores and retrieves key/value pairs between separate executions. 

I still need to complete the README. 
I will probably just include a description of the project, the purpose of main.py, and instructions for running all six commands from the terminal.

Over the past few sessions, I created quite a few CSV and index files for testing. 
I am going to remove these files from the repo before submitting.
I am going to look at the devlog and commit history to make sure everything is recorded correctly.

# 12-5-2026 9:01pm - Session 6 End
I reviewed the project specifications and grading rubric again to make sure I did not miss any requirements. 
I did some final testing on all 6 commands and checked that the program correctly stored and retrieved key/value pairs between separate executions.
I did not find any problems during the final tests, so I decided to keep main.py unchanged.

I completed the README with a description of the project, the purpose of each file, and instructions for running all 6 commands.
I also removed the unnecessary CSV files, index files, and other files that were generated during testing.
This should be my last commit before I submit everything.