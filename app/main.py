import sys
import os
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


if __name__ == "__main__":
   main()
