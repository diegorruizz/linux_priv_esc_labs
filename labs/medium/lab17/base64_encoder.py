import base64

def main():
    print("Welcome to the Base64 Encoder!")
    user_input = input("Enter a string to base64 encode it: ")

    try:
        # Convert the input string to bytes and then encode it in base64
        encoded_bytes = base64.b64encode(user_input.encode("utf-8"))

        # Convert the base64 bytes back to a string
        encoded_str = encoded_bytes.decode("utf-8")

        print(f"Encoded string: {encoded_str}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
