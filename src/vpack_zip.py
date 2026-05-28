import shutil, os, sys

choice = sys.argv[1]
arg = sys.argv[2]

if choice == "mcpack":
	shutil.make_archive(arg, "zip", root_dir=arg, base_dir=".")
	os.rename(f"{arg}.zip", f"{arg}.mcpack")
elif choice == "mcaddon":
	print("under development!")
