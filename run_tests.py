import subprocess
import sys


def run_test(input_file, description):
    print(f"\n{'='*60}")
    print(f"Test: {description}")
    print(f"{'='*60}")
    
    with open(input_file, 'r') as f:
        input_data = f.read()
    
    print(f"\nInput ({input_file}):")
    print(input_data)
    
    result = subprocess.run(
        [sys.executable, 'config_translator.py'],
        input=input_data,
        capture_output=True,
        text=True
    )
    
    print(f"\nOutput (TOML):")
    print(result.stdout)
    
    if result.stderr:
        print(f"\nErrors:")
        print(result.stderr)
    
    print(f"\nReturn code: {result.returncode}")


def main():
    tests = [
        ('test_server_config.txt', 'Server Configuration (Network Domain)'),
        ('test_education_config.txt', 'University Course (Education Domain)'),
    ]
    
    for test_file, description in tests:
        run_test(test_file, description)
    
    print(f"\n{'='*60}")
    print("All tests completed!")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
