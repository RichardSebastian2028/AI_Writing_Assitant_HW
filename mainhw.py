import os
from google import genai
from google.genai import types
import config
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)

# Initialize the Gemini API client
client = genai.GeminiClient(api_key=config.GEMINI_API_KEY)

# Function to get a response from the Gemini API
def generate_response(prompt, temperature=0.3):
    """Generate a response from Gemini API."""
    try:
        contents = [types.Content(role="user", parts=[types.Part(text=prompt)])]
        config_params = types.GenerateContentConfig(temperature=temperature)
        response = client.models.generate_content(
            model="gemini-2.0-flash", contents=contents, config=config_params
        )
        return response.candidates[0].content.parts[0].text
    except Exception as e:
        return f"Error: {str(e)}"

# ==============================
# Step 1: Get essay details
# ==============================
def get_essay_details():
    print(Fore.CYAN + "\n==== Welcome to the AI Writing Assistant! ====\n")

    topic = input(Fore.YELLOW + "Enter the essay topic: ").strip()
    essay_type = input(Fore.YELLOW + "What type of essay is it? (e.g., argumentative, descriptive, narrative): ").strip()

    # Word count selection with validation
    word_count_dict = {'1': 300, '2': 900, '3': 1200, '4': 2000}
    while True:
        print(Fore.GREEN + "\nSelect the desired word count:")
        for key, val in word_count_dict.items():
            print(Fore.GREEN + f"{key}) {val} words")
        word_choice = input(Fore.YELLOW + "Enter your choice (1-4): ").strip()
        if word_choice in word_count_dict:
            length = word_count_dict[word_choice]
            break
        else:
            print(Fore.RED + "Invalid choice. Please enter 1–4.")

    target_audience = input(Fore.YELLOW + "Who is the target audience? (e.g., students, professionals, general public): ").strip()
    specific_points = input(Fore.YELLOW + "Any specific points or arguments to include? (leave blank if none): ").strip()
    stance = input(Fore.YELLOW + "What is your stance on the topic? (e.g., For, Against, Neutral): ").strip()
    reference = input(Fore.YELLOW + "Any references or sources to include? (leave blank if none): ").strip()
    writing_style = input(Fore.YELLOW + "Preferred writing style? (e.g., formal, informal, persuasive): ").strip()
    outline_needed = input(Fore.YELLOW + "Would you like to generate an outline first? (yes/no): ").lower().strip()

    return {
        "topic": topic,
        "essay_type": essay_type,
        "length": length,
        "target_audience": target_audience,
        "specific_points": specific_points,
        "stance": stance,
        "reference": reference,
        "writing_style": writing_style,
        "outline_needed": outline_needed
    }

# ==============================
# Step 2: Build Prompts
# ==============================
def build_prompt(details, section):
    """Helper to build different essay prompts."""
    if section == "intro":
        return f"Write a captivating introduction for a {details['essay_type']} essay about {details['topic']} with the stance '{details['stance']}'."
    elif section == "body_full":
        return (
            f"Write a detailed {details['essay_type']} essay about {details['topic']} with the stance '{details['stance']}'. "
            f"The essay should be about {details['length']} words, targeting {details['target_audience']}. "
            f"{'Include these points: ' + details['specific_points'] if details['specific_points'] else ''} "
            f"Use a {details['writing_style']} writing style. "
            f"{'Include references: ' + details['reference'] if details['reference'] else ''}"
        )
    elif section == "body_step":
        return (
            f"Write step-by-step arguments for the essay on {details['topic']} with the stance '{details['stance']}'. "
            "Provide reasoning and evidence for each step."
        )
    elif section == "conclusion":
        return f"Write a strong conclusion for a {details['essay_type']} essay about {details['topic']} reinforcing the stance '{details['stance']}'."
    elif section == "outline":
        return f"Create a structured outline for a {details['essay_type']} essay about {details['topic']}."
    return ""

# ==============================
# Step 3: Generate Essay Content
# ==============================
def generate_essay_content(details):
    while True:
        try:
            temperature = float(input(Fore.YELLOW + "Creativity level (0.1 = structured, 1.0 = creative): "))
            if 0.1 <= temperature <= 1.0:
                break
            else:
                print(Fore.RED + "Please enter a value between 0.1 and 1.0.")
        except ValueError:
            print(Fore.RED + "Invalid input. Please enter a number.")

    # Outline
    if details["outline_needed"] == "yes":
        outline = generate_response(build_prompt(details, "outline"), temperature)
        print(Fore.CYAN + "\n--- Outline ---")
        print(Fore.GREEN + outline)

    # Introduction
    introduction = generate_response(build_prompt(details, "intro"), temperature)
    print(Fore.CYAN + "\n--- Introduction ---")
    print(Fore.GREEN + introduction)

    # Body
    body_style = input(Fore.YELLOW + "Write body step by step or full draft? (step/full): ").strip().lower()
    if body_style == "full":
        body = generate_response(build_prompt(details, "body_full"), temperature)
        print(Fore.CYAN + "\n--- Body ---")
        print(Fore.GREEN + body)
    else:
        body = generate_response(build_prompt(details, "body_step"), temperature)
        print(Fore.CYAN + "\n--- Body (Step-by-step) ---")
        print(Fore.GREEN + body)

    # Conclusion
    conclusion = generate_response(build_prompt(details, "conclusion"), temperature)
    print(Fore.CYAN + "\n--- Conclusion ---")
    print(Fore.GREEN + conclusion)

    return introduction, body, conclusion, temperature

# ==============================
# Step 4: Feedback & Revisions
# ==============================
def feedback_and_revisions(full_text, temperature):
    feedback = input(Fore.YELLOW + "\nHow satisfied are you? (1–5): ").strip()
    if feedback != "5":
        revision_details = input(Fore.YELLOW + "Enter revision details: ")
        revision_prompt = f"Revise the following essay based on this feedback: {revision_details}\n\nEssay:\n{full_text}"
        revised_essay = generate_response(revision_prompt, temperature)
        print(Fore.CYAN + "\n--- Revised Essay ---")
        print(Fore.GREEN + revised_essay)
        full_text = revised_essay
    else:
        print(Fore.CYAN + "\nThank you for using the AI Writing Assistant!")

    # Save option
    save_choice = input(Fore.YELLOW + "Save essay to file? (yes/no): ").strip().lower()
    if save_choice == "yes":
        with open("essay.txt", "w", encoding="utf-8") as f:
            f.write(full_text)
        print(Fore.GREEN + "Essay saved as essay.txt")

# ==============================
# Main Function
# ==============================
def run_activity():
    details = get_essay_details()
    intro, body, conclusion, temperature = generate_essay_content(details)
    full_text = intro + "\n\n" + body + "\n\n" + conclusion
    feedback_and_revisions(full_text, temperature)

if __name__ == "__main__":
    run_activity()
