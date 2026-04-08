def is_palindrome(word):
    """
    Check if a word is a palindrome (reads the same forwards and backwards).
    
    Args:
        word: The word to check
        
    Returns:
        bool: True if the word is a palindrome, False otherwise
    """
    # Convert to lowercase and remove non-alphanumeric characters for comparison
    cleaned = ''.join(char.lower() for char in str(word) if char.isalnum())
    return cleaned == cleaned[::-1]


def main():
    """Main function to run the palindrome checker."""
    print("=== Palindrome Checker ===")
    print("Enter a word to check if it's a palindrome (or 'quit' to exit)\n")
    
    while True:
        word = input("Enter a word: ").strip()
        
        if word.lower() == 'quit':
            print("Goodbye!")
            break
        
        if not word:
            print("Please enter a word.")
            continue
        
        if is_palindrome(word):
            print(f"'{word}' is a palindrome!")
        else:
            print(f"'{word}' is NOT a palindrome.")


if __name__ == "__main__":
    main()
