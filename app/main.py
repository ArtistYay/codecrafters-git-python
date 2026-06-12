import sys
import os
<<<<<<< HEAD
import zlib # importing the zlib library to decompress the file since git automatically zips files with zlib
import hashlib 

def main():
    print("Logs from your program will appear here!", file=sys.stderr)
    command = sys.argv[1] # Creating a variable that stores the command the user passes through the termina

    if command == "init": # checks the command variable to see if it equals the word init
        os.mkdir(".git")
        os.mkdir(".git/objects")
        os.mkdir(".git/refs") # initializes a git directory where the folder/files are
        with open(".git/HEAD", "w") as f: # opens the head file and writes to it, HEAD is like a bookmark. It tells Git "this is where you currently are" in the repository
            f.write("ref: refs/heads/main\n") # writes to the head that it's on the main branch
        print("Initialized git directory")

    elif command == "cat-file":
        hash = sys.argv[3]
        folderName = hash[:2] # spilting the hash, the first two is the folder name and after the first two is the file name
        fileName = hash[2:] # git splits the hash to avoid having millions of files in a single directory (prevents inode exhaustion)
        filePath = f".git/objects/{folderName}/{fileName}" # used an an f string to simplify concatenation, this is building out the file path.
        with open(filePath, "rb") as file:
            data = file.read() # opens up the file to read it in binary because the file is compressed
            alibDecompress = zlib.decompress(data) # decompresses the file and stores it in a variable
            splitBinary = alibDecompress.split(b"\x00") # git adds a separator or null byte to figure out what is the header and what is the content of the file so we need to split it out.
            finalOutput = splitBinary[1].decode() # giving a variable and decoding the binary that was split from the file.
            sys.stdout.write(finalOutput) # used sys.stdout.write() instead of print() because print() appends a new line by default which throws off the tester.

    elif command == "hash-object":
        fileName = sys.argv[3] # When the user is trying to use the hash object command and gives a file the variable takes that and stores it and the file is at index 3
        with open(fileName, "rb") as file:
            content = file.read() # opens the file to read it since it's in binary I have to specify to open it as binary, give a variable to store the file contents
        header = f"blob {len(content)}\x00" # created the header of the file using an f string and encoding it, the header needs to know the length of the cotent so git can know and use a null separator. used .encode() because content is bytes and going to combine them
        encodingHeader = header.encode() # encoding the header
        combining = encodingHeader + content # combining the encoded header with the content to hash them together. the hash needs to represent the complete blob object not just the file contents. If two files had the same content but different headers, Git needs to be able to tell them apart. The header includes the type and size, so hashing everything together makes the hash a unique fingerprint for the entire object
        sha1Hash = hashlib.sha1(combining).hexdigest() # sha1hash of the content and header and converts the hash into a readable 40-character string of hexadecimal characters.
        alibCompress = zlib.compress(combining) # compresses the header and content to save disk space
        folderName = sha1Hash[:2] # gets the folder name which is the first two characters of the hash
        fileName2 = sha1Hash[2:] # gets the file name which is the hash after the two characters
        os.mkdir(f".git/objects/{folderName}/") # makes a directory based on the foldername, if the folder doesn't exist yet, Python will error when you try to write a file into it. You have to create the folder first before you can put anything inside it.
        filePath = f".git/objects/{folderName}/{fileName2}" # sets a variable that creates the file path of the object
        with open(filePath, "wb") as file: 
            data = file.write(alibCompress) # writes the compressed binary file to the specified file path
        sys.stdout.write(sha1Hash) # outputs hash to the terminal
        
    else:
        raise RuntimeError(f"Unknown command #{command}")


      
=======
import zlib

def main(): 
   print("Logs from your program will appear here!", file=sys.stderr)
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    # TODO: Uncomment the code below to pass the first stage
   command = sys.argv[1]
   if command == "init":
     os.mkdir(".git")
     os.mkdir(".git/objects")
     os.mkdir(".git/refs")
     with open(".git/HEAD", "w") as f:
         f.write("ref: refs/heads/main\n")
     print("Initialized git directory")
   elif command == 'cat-file':
      hash = sys.argv[3]
      folderName = hash[:2]
      fileName = hash[2:]
      filePath = f".git/objects/{folderName}/{fileName}"
      with open(filePath, "rb") as file:
         data = file.read()
         alibDecompress = zlib.decompress(data)
         splitBinary = alibDecompress.split(b"\x00")
         finalOutput = splitBinary[1].decode()
         sys.stdout.write(finalOutput)
   else:
       raise RuntimeError(f"Unknown command #{command}")

>>>>>>> 92fbb09d71010f428d50504498cb07457e4721f8

if __name__ == "__main__":
   main()
