import subprocess
import sys
import os


def run_test(input_file, description):
    print(f"\n{'='*70}")
    print(f"Test: {description}")
    print(f"File: {input_file}")
    print(f"{'='*70}")
    
    if not os.path.exists(input_file):
        print(f"ERROR: File {input_file} not found")
        return False
    
    with open(input_file, 'r', encoding='utf-8') as f:
        input_data = f.read()
    
    print(f"\nInput:")
    print(input_data)
    
    result = subprocess.run(
        [sys.executable, 'config_translator.py'],
        input=input_data,
        capture_output=True,
        text=True,
        encoding='utf-8'
    )
    
    print(f"\nOutput (TOML):")
    print(result.stdout)
    
    if result.stderr:
        print(f"\nErrors/Warnings:")
        print(result.stderr)
        return False
    
    if result.returncode == 0:
        print("\n✓ Test PASSED")
        return True
    else:
        print(f"\n✗ Test FAILED (return code: {result.returncode})")
        return False


def main():
    tests = [
        ('test_simple_number.txt', 'Simple Number'),
        ('test_simple_array.txt', 'Simple Array'),
        ('test_simple_dict.txt', 'Simple Dictionary'),
        ('test_nested_array.txt', 'Nested Arrays'),
        ('test_nested_dict.txt', 'Nested Dictionaries with Constant References'),
        ('test_const_ref.txt', 'Constant References in Values'),
        ('test_empty_collections.txt', 'Empty Arrays and Dictionaries'),
        ('test_server_config.txt', 'Complex Example: Server Configuration'),
        ('test_education_config.txt', 'Complex Example: Education System'),
    ]
    
    passed = 0
    failed = 0
    
    for test_file, description in tests:
        if run_test(test_file, description):
            passed += 1
        else:
            failed += 1
    
    print(f"\n{'='*70}")
    print(f"Test Summary:")
    print(f"  Passed: {passed}")
    print(f"  Failed: {failed}")
    print(f"  Total:  {passed + failed}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
