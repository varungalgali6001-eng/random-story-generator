import json
import random
import os
from datetime import datetime

def log_generation(func):
    def wrapper(*args, **kwargs):
        story, meta = func(*args, **kwargs) 
        log_line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Generated {meta['genre']} story using template {meta['template_index']}\n"
        with open("stories_log.txt", "a", encoding="utf-8") as log_file:
            log_file.write(log_line)
        return story, meta
    return wrapper

def add_article(phrase: str) -> str:
    """Return 'a' or 'an' before a phrase based on first letter."""
    if not phrase:
        return phrase
    first = phrase.strip()[0].lower()
    if first in "aeiou":
        return f"an {phrase}"
    else:
        return f"a {phrase}"

format_title = lambda g: f"*** {g.upper()} STORY ***"

class StoryTemplate:
    def __init__(self, genre, template_text, keywords):
        self.genre = genre
        self.template_text = template_text
        self.keywords = keywords  

    def fill(self, **kwargs) -> str:
        """Fill the template with given keyword arguments."""
        return self.template_text.format(**kwargs)

    def to_dict(self) -> dict:
        return {
            "genre": self.genre,
            "template_text": self.template_text,
            "keywords": self.keywords
        }

class StoryGenerator:
    def __init__(self, word_bank_file="word_bank.json", output_dir="stories"):
        self.word_bank_file = word_bank_file
        self.output_dir = output_dir
        self.templates = self._create_templates()
        self.word_bank = {}
        self.load_word_bank()
        # Create output directory if not exists
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def _create_templates(self):
        """Create some basic templates for each genre."""
        templates = {
            "fantasy": [
                StoryTemplate(
                    "fantasy",
                    "{hero} was walking through {setting} when suddenly {conflict}. "
                    "With courage, {hero} faced it, only to discover {twist}. "
                    "Eventually, {resolution}.",
                    ["hero", "setting", "conflict", "twist", "resolution"]
                ),
                StoryTemplate(
                    "fantasy",
                    "In the land of {setting}, {hero} lived a quiet life until {conflict}. "
                    "Gathering their strength, {hero} journeyed forward and found that {twist}. "
                    "From that day, {resolution}.",
                    ["hero", "setting", "conflict", "twist", "resolution"]
                )
            ],
            "horror": [
                StoryTemplate(
                    "horror",
                    "{hero} entered the {setting}, thinking it was just {article_setting}. "
                    "Suddenly, {conflict}. As fear grew, {hero} realized {twist}. "
                    "By the end, {resolution}.",
                    ["hero", "setting", "article_setting", "conflict", "twist", "resolution"]
                )
            ],
            "sci-fi": [
                StoryTemplate(
                    "sci-fi",
                    "On the {setting}, {hero} was on duty when {conflict}. "
                    "Trying to stay calm, {hero} discovered that {twist}. "
                    "In the aftermath, {resolution}.",
                    ["hero", "setting", "conflict", "twist", "resolution"]
                )
            ],
            "comedy": [
                StoryTemplate(
                    "comedy",
                    "At the {setting}, {hero} just wanted a normal day, but then {conflict}. "
                    "Everyone watched as {twist}. "
                    "In the end, {resolution}.",
                    ["hero", "setting", "conflict", "twist", "resolution"]
                )
            ],
            "adventure": [
                StoryTemplate(
                    "adventure",
                    "{hero} set out across the {setting}, not expecting much until {conflict}. "
                    "Pushing forward, {hero} soon realized {twist}. "
                    "Ultimately, {resolution}.",
                    ["hero", "setting", "conflict", "twist", "resolution"]
                )
            ]
        }
        return templates

    def load_word_bank(self):
        """Load words from JSON file."""
        try:
            with open(self.word_bank_file, "r", encoding="utf-8") as f:
                self.word_bank = json.load(f)
        except FileNotFoundError:
            print(f"Error: {self.word_bank_file} not found. Please create it in the same folder.")
            self.word_bank = {}

    def random_choice(self, items: list) -> str:
        """Return a random item from a list."""
        return random.choice(items)

    def choose_template(self, genre: str) -> StoryTemplate:
        """Pick a random template for the selected genre."""
        if genre not in self.templates:
            raise ValueError("Genre not supported")
        return self.random_choice(self.templates[genre])

    @log_generation
    def generate_story(self, genre: str, hero_name: str, length: str = "short"):
        """
        Generate a story based on genre, hero name and length.
        Returns: (story_text, meta_dict) – but decorator processes meta.
        """
        genre = genre.lower()

        if genre not in self.word_bank:
            raise ValueError(f"Genre '{genre}' not found in word_bank.json")

        data = self.word_bank[genre]

        setting = self.random_choice(data["settings"])
        conflict = self.random_choice(data["conflicts"])
        twist = self.random_choice(data["twists"])
        resolution = self.random_choice(data["resolutions"])

        # Some length handling: add extra sentences if medium/long
        extra = ""
        if length == "medium":
            extra = f" {hero_name} hesitated for a moment, wondering if this was all a dream."
        elif length == "long":
            extra = (
                f" {hero_name} hesitated for a moment, wondering if this was all a dream. "
                f"Memories flashed before their eyes as they remembered why they started this journey. "
                f"With every step, {hero_name} felt the weight of destiny guiding them forward."
            )

        template = self.choose_template(genre)
        template_index = self.templates[genre].index(template) + 1  # for logging (1-based)

        article_setting = add_article(setting)

        filled_story = template.fill(
            hero=hero_name,
            setting=setting,
            article_setting=article_setting,
            conflict=conflict,
            twist=twist,
            resolution=resolution
        )

        title = format_title(genre)
        final_story = f"{title}\n\n{filled_story}{extra}\n"

        meta = {
            "genre": genre,
            "template_index": template_index,
            "length": length
        }
        return final_story, meta

    def save_story(self, story_text: str, genre: str) -> str:
        """Save story to a text file inside the output directory."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"story_{genre}_{timestamp}.txt"
        file_path = os.path.join(self.output_dir, filename)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(story_text)
        return file_path

def main():
    generator = StoryGenerator()

    while True:
        print("\n==== RANDOM STORY GENERATOR ====")
        print("1. Generate a new story")
        print("2. Exit")
        choice = input("Enter your choice (1/2): ").strip()

        if choice == "2":
            print("Goodbye!")
            break
        elif choice == "1":
            print("\nAvailable genres: fantasy, horror, sci-fi, comedy, adventure")
            genre = input("Select genre: ").strip().lower()
            hero = input("Enter hero name: ").strip()

            print("\nSelect length: short / medium / long")
            length = input("Length: ").strip().lower()
            if length not in ["short", "medium", "long"]:
                print("Invalid length, defaulting to 'short'.")
                length = "short"

            try:
                story, meta = generator.generate_story(genre, hero, length)
            except ValueError as e:
                print(f"Error: {e}")
                continue

            print("\nGenerated Story:\n")
            print(story)

            save = input("Save story? (yes/no): ").strip().lower()
            if save in ["yes", "y"]:
                path = generator.save_story(story, meta["genre"])
                print(f"Story saved as: {path}")
            else:
                print("Story not saved.")

        else:
            print("Invalid choice. Please select 1 or 2.")

if __name__ == "__main__":
    main()
