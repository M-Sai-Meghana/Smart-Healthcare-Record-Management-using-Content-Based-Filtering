import pandas as pd
import unicodedata
import re

def normalize_text(text):
    """Remove hidden spaces, special characters, and extra commas."""
    text = unicodedata.normalize("NFKC", str(text))  # Normalize text
    text = text.encode("ascii", "ignore").decode()  # Remove non-ASCII characters
    text = re.sub(r"\s+", "", text).strip()  # Replace multiple spaces with a single space
    text = text.replace(",", "").lower()  # Remove commas and convert to lowercase
    return text

def clean_dataset(input_file="zocdoc.csv", output_file="zocdoc_cleaned.csv"):
    # Load the CSV file
    df = pd.read_csv(input_file)

    # Apply cleaning to Email & Password
    df["Email"] = df["Email"].apply(normalize_text)
    df["Password"] = df["Password"].apply(normalize_text)

    # Save the cleaned file
    df.to_csv(output_file, index=False)

    print(f"Dataset cleaned and saved as {output_file}")

    # Print first 10 rows with Email & Password columns
    print("\n--- Cleaned Data Preview ---")
    print(df[['Email', 'Password']].head(10))  # Display first 10 rows

# Run the function
clean_dataset()
