import sys
import os
import zlib # importing the zlib library to decompress the file since git automatically zips files with zlib
import hashlib
import urllib.request

def createBlob(fileName): # putting the creating blob from elif command == "hash-object" into a function.
    with open(fileName, "rb") as file:
        content = file.read()  # opens the file to read it since it's in binary I have to specify to open it as binary, give a variable to store the file contents
    header = f"blob {len(content)}\x00"  # created the header of the file using an f string and encoding it, the header needs to know the length of the cotent so git can know and use a null separator. used .encode() because content is bytes and going to combine them
    encodingHeader = header.encode()  # encoding the header
    combining = encodingHeader + content  # combining the encoded header with the content to hash them together. the hash needs to represent the complete blob object not just the file contents. If two files had the same content but different headers, Git needs to be able to tell them apart. The header includes the type and size, so hashing everything together makes the hash a unique fingerprint for the entire object
    sha1Hash = hashlib.sha1(combining).hexdigest()  # sha1 hash of the content and header and converts the hash into a readable 40-character string of hexadecimal characters.
    alibCompress = zlib.compress(combining)  # compresses the header and content to save disk space
    folderName = sha1Hash[:2]  # gets the folder name which is the first two characters of the hash
    fileName2 = sha1Hash[2:]  # gets the file name which is the hash after the two characters
    os.makedirs( f".git/objects/{folderName}/", exist_ok=True)  # makes a directory based on the foldername, if the folder doesn't exist yet, Python will error when you try to write a file into it. You have to create the folder first before you can put anything inside it. Changed it to os.makedirs() with exist_ok=True so it doesn't complain if it already exists
    filePath = f".git/objects/{folderName}/{fileName2}"  # sets a variable that creates the file path of the object
    with open(filePath, "wb") as file:
        data = file.write(alibCompress)  # writes the compressed binary file to the specified file path
    return sha1Hash

def writeTree(directory): # created a function to create the tree which gets the current directory of the user as the argument
    listCurrentdirectory = os.listdir(directory) # set a variable and lists all files and directories (folders) in the current directory
    listCurrentdirectory.sort() # sorts them alphabetically
    entries = []
    for x in listCurrentdirectory:
        fullPath = os.path.join(directory, x)
        if x == ".git":
            continue
        if os.path.isfile(fullPath): # checks to see if it's a file
           sha1Hash = createBlob(fullPath)
           entries.append(("100644", x, sha1Hash))
        if os.path.isdir(fullPath): # checks to see if it's a directory (folder)
            sha1Hash = writeTree(fullPath)
            entries.append(("40000", x, sha1Hash))
    treeContent = b""
    for mode, name, sha1Hash in entries:
        convert = bytes.fromhex(sha1Hash)
        treeContent += f"{mode} {name}\0".encode() + convert
    treeHeader = f"tree {len(treeContent)}\0"
    encodingHeader = treeHeader.encode()
    combiningHeadercontent = encodingHeader + treeContent
    sha1Hash = hashlib.sha1(combiningHeadercontent).hexdigest()
    alibCompress = zlib.compress(combiningHeadercontent)
    folderName = sha1Hash[:2]
    fileName2 = sha1Hash[2:]
    os.makedirs(f".git/objects/{folderName}/", exist_ok=True)
    filePath = f".git/objects/{folderName}/{fileName2}"
    with open(filePath, "wb") as file:
        data = file.write(alibCompress)
    return sha1Hash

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
        sha1Hash = createBlob(fileName)
        sys.stdout.write(sha1Hash) # outputs hash to the terminal

    elif command == "ls-tree":
        sha1Hash = sys.argv[3] # Get the tree sha1 hash from sys.argv[3]
        folderName = sha1Hash[:2]
        fileName = sha1Hash[2:]
        filePath = f".git/objects/{folderName}/{fileName}" # Build the file path (same as before)
        with open(filePath, "rb") as file:
            contents = file.read()
            alibDecompress = zlib.decompress(contents) # Read and decompress the file
            splitFile = alibDecompress.split(b"\x00", 1) # Strip the header by splitting on \0
            entries = splitFile[1]
        position = 0
        while position < len(entries):
            positionOfnull = entries.index(b"\x00", position) # find the position of \0
            modeAndname = entries[position:positionOfnull] # extract mode and name
            Output = modeAndname.decode() # decode
            finalOutput = Output.split(" ", 1) # split the space
            name = finalOutput[1] # get the name which is index 1 and set the variable
            print(name)
            position = positionOfnull + 1 + 20 # skip 20 bytes for SHA and move to the next entry

    elif command == "write-tree":
        sha1Hash = writeTree(".")
        sys.stdout.write(sha1Hash)

    elif command == "commit-tree":
        commitString = (f"tree {sys.argv[2]}\n"
                        f"parent {sys.argv[4]}\n"
                        f"author John Doe <john@example.com> 1234567890 +0000\n" #hardcoded
                        f"committer John Doe <john@example.com> 1234567890 +0000\n" #hardcoded
                        f"\n"
                        f"{sys.argv[6]}\n")
        header = f"commit {len(commitString)}\x00"
        encodingHeader = header.encode()
        encodingcommitString = commitString.encode()
        combining = encodingHeader + encodingcommitString
        sha1Hash = hashlib.sha1(combining).hexdigest()
        alibCompress = zlib.compress(combining)
        folderName = sha1Hash[:2]
        fileName2 = sha1Hash[2:]
        os.makedirs(f".git/objects/{folderName}/",exist_ok=True)
        filePath = f".git/objects/{folderName}/{fileName2}"
        with open(filePath, "wb") as file:
            data = file.write(alibCompress)
        sys.stdout.write(sha1Hash)

    elif command == "clone":
        url = sys.argv[2]
        destinationDir = sys.argv[3]
        os.mkdir(destinationDir)
        os.chdir(destinationDir)
        os.mkdir(".git")
        os.mkdir(".git/objects")
        os.mkdir(".git/refs")
        with open(".git/HEAD","w") as f:
            f.write("ref: refs/heads/main\n")
        print("Initialized git directory")
        request = urllib.request.Request(
            f"{url}/info/refs?service=git-upload-pack",
            headers={"Git-Protocol": "version=2"}
        )
        with urllib.request.urlopen(request) as response:
            data = response.read()
            print(data, file=sys.stderr)

    else:
        raise RuntimeError(f"Unknown command #{command}")

if __name__ == "__main__":
    main()
