import sys
import subprocess
import os

def main():
    print("--------------------------------------------------")
    print("   Certificate Generator Selector")
    print("--------------------------------------------------")
    print("1. MS Word (Uses docx2pdf - Requires MS Word installed)")
    print("2. LibreOffice (Uses headless mode - Requires LibreOffice installed)")
    print("--------------------------------------------------")
    
    choice = input("Enter your choice (1 or 2): ").strip()
    
    script_map = {
        '1': 'ms_word_writer.py',
        '2': 'libre_office_writer.py'
    }
    
    script = script_map.get(choice)
    
    if not script:
        print("Invalid choice. Exiting.")
        sys.exit(1)
        
    print(f"\nLaunching {script}...\n")
    
    # Run the selected script using the same python interpreter
    try:
        subprocess.run([sys.executable, script], check=True)
    except subprocess.CalledProcessError as e:
        print(f"\nError occurred while running {script}.")
        sys.exit(e.returncode)
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(1)

if __name__ == "__main__":
    main()
