"""
Malayalam Spell CheckeR
Features:
- Dictionary-based spell checking
- Malayalam tokenization
- Levenshtein distance for suggestions
- Clean tkinter GUI
- Batch text processing
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import re
from typing import List, Set, Tuple
from collections import defaultdict
import difflib


class MalayalamSpellChecker:
    def __init__(self):
        """Initialize the Malayalam Spell Checker with dictionary and UI"""
        self.malayalam_dict = self._load_malayalam_dictionary()
        self.setup_ui()

    def _load_malayalam_dictionary(self) -> Set[str]:
        """Load a comprehensive Malayalam dictionary"""
        # Extensive Malayalam word dictionary
        words = {
            # Basic words
            "അക്ഷരം", "അഗ്നി", "അങ്ങനെ", "അടുക്കള", "അത്", "അപ്പൻ", "അമ്മ", "അരി", "അവൻ", "അവൾ",

            # Common verbs
            "ആകുക", "ആയിരിക്കുക", "ആസ്വദിക്കുക", "ഇരിക്കുക", "ഇഷ്ടപ്പെടുക", "ഉണ്ടാക്കുക", "ഉണ്ടാകുക",
            "ഏറ്റുപറയുക", "ഓടുക", "കളിക്കുക", "കാണുക", "കേൾക്കുക", "ചെയ്യുക", "തിന്നുക", "നടക്കുക",
            "നിൽക്കുക", "പഠിക്കുക", "പറയുക", "പോകുക", "മനസ്സിലാക്കുക", "വരുക", "വായിക്കുക", "വിളിക്കുക",

            # Nouns
            "ആകാശം", "ആനന്ദം", "ആയുധം", "ആഴ്ച", "ഇന്ന്", "ഉപവാസം", "എണ്ണം", "ഏകാന്തത", "ഓർമ്മ", "കടൽ",
            "കല", "കാട്", "കാലാവസ്ഥ", "കുടുംബം", "കൈ", "ചായ", "ചിത്രം", "ജീവിതം", "തല", "ദിവസം",
            "നക്ഷത്രം", "നഗരം", "നാട്", "പക്ഷി", "പത്രം", "പഴം", "പുസ്തകം", "പൂവ്", "മഴ", "മരം",
            "മലയാളം", "മനുഷ്യൻ", "യാത്ര", "രാത്രി", "വീട്", "വെള്ളം", "സമയം", "സൂര്യൻ", "സ്നേഹം",

            # Adjectives
            "അടിപൊളി", "അഴകുള്ള", "ചെറിയ", "വലിയ", "നല്ല", "മോശം", "പുതിയ", "പഴയ", "ശരിയായ", "തെറ്റായ",
            "സന്തോഷകരമായ", "ദുഃഖകരമായ", "എളുപ്പമായ", "പ്രയാസമായ", "വേഗമുള്ള", "പതുക്കെയുള്ള",

            # Numbers
            "ഒന്ന്", "രണ്ട്", "മൂന്ന്", "നാല്", "അഞ്ച്", "ആറ്", "ഏഴ്", "എട്ട്", "ഒമ്പത്", "പത്ത്",

            # Pronouns
            "ഞാൻ", "നീ", "അവൻ", "അവൾ", "നാം", "നിങ്ങൾ", "അവർ", "ഇത്", "അത്", "എത്",

            # Particles and conjunctions
            "ആണ്", "അല്ല", "ഉം", "ഓ", "കാണുന്നു", "കൊണ്ട്", "ചെയ്ത്", "പറഞ്ഞു", "വന്നു", "പോയി",

            # Colors
            "ചുവപ്പ്", "നീല", "പച്ച", "മഞ്ഞ", "കറുപ്പ്", "വെള്ള", "തവിട്ടുനിറം", "ധൂമ്രനൂൽ",

            # Body parts
            "തല", "കണ്ണ്", "മൂക്ക്", "വായ", "കാത്", "കൈ", "കാൽ", "വയറ്", "നെഞ്ച്", "പുറം",

            # Food items
            "അരി", "ചോറ്", "കറി", "മീൻ", "ഇറച്ചി", "പാൽ", "പഴം", "പച്ചക്കറി", "ചായ", "കാപ്പി",

            # Nature
            "സൂര്യൻ", "ചന്ദ്രൻ", "നക്ഷത്രം", "മഴ", "കാറ്റ്", "തീ", "വെള്ളം", "മണ്ണ്", "വിത്ത്", "ചെടി"
        }

        return words

    def malayalam_tokenize(self, text: str) -> List[str]:
        """
        Simple Malayalam tokenization
        Splits on spaces and punctuation while preserving Malayalam characters
        """
        # Remove punctuation but keep Malayalam characters and spaces
        malayalam_pattern = r'[^\u0d00-\u0d7f\s]+'
        cleaned_text = re.sub(malayalam_pattern, ' ', text)

        # Split on whitespace and filter empty strings
        tokens = [token.strip() for token in cleaned_text.split() if token.strip()]
        return tokens

    def levenshtein_distance(self, s1: str, s2: str) -> int:
        """Calculate Levenshtein distance between two strings"""
        if len(s1) < len(s2):
            return self.levenshtein_distance(s2, s1)

        if len(s2) == 0:
            return len(s1)

        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]

    def get_suggestions(self, word: str, max_suggestions: int = 5) -> List[str]:
        """Get spelling suggestions for a word using multiple algorithms"""
        if not word:
            return []

        suggestions = []

        # Method 1: Levenshtein distance
        word_distances = []
        for dict_word in self.malayalam_dict:
            distance = self.levenshtein_distance(word, dict_word)
            word_distances.append((dict_word, distance))

        # Sort by distance and take top suggestions
        word_distances.sort(key=lambda x: x[1])
        levenshtein_suggestions = [w for w, d in word_distances[:max_suggestions] if d <= 3]

        # Method 2: Difflib sequence matcher for additional suggestions
        difflib_suggestions = difflib.get_close_matches(
            word, self.malayalam_dict, n=max_suggestions, cutoff=0.6
        )

        # Combine and deduplicate suggestions
        all_suggestions = levenshtein_suggestions + difflib_suggestions
        seen = set()
        for suggestion in all_suggestions:
            if suggestion not in seen:
                suggestions.append(suggestion)
                seen.add(suggestion)
                if len(suggestions) >= max_suggestions:
                    break

        return suggestions

    def check_word(self, word: str) -> Tuple[bool, List[str]]:
        """
        Check if a word is spelled correctly
        Returns (is_correct, suggestions)
        """
        if not word:
            return True, []

        # Clean the word
        cleaned_word = word.strip()
        if not cleaned_word:
            return True, []

        # Check if word exists in dictionary
        is_correct = cleaned_word in self.malayalam_dict
        suggestions = [] if is_correct else self.get_suggestions(cleaned_word)

        return is_correct, suggestions

    def check_text(self, text: str) -> List[Tuple[str, bool, List[str]]]:
        """
        Check spelling of entire text
        Returns list of (word, is_correct, suggestions) tuples
        """
        words = self.malayalam_tokenize(text)
        results = []

        for word in words:
            is_correct, suggestions = self.check_word(word)
            results.append((word, is_correct, suggestions))

        return results

    def setup_ui(self):
        """Setup the tkinter user interface"""
        self.root = tk.Tk()
        self.root.title("മലയാളം അക്ഷരത്തെറ്റ് പരിശോധന - Malayalam Spell Checker")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')

        # Configure style
        style = ttk.Style()
        style.theme_use('clam')

        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # Title
        title_label = ttk.Label(
            main_frame,
            text="Malayalam Spell Checker",
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # Single word checker
        ttk.Label(main_frame, text="Single word test:", font=("Arial", 12, "bold")).grid(
            row=1, column=0, sticky=tk.W, pady=(0, 10)
        )

        word_frame = ttk.Frame(main_frame)
        word_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        word_frame.columnconfigure(0, weight=1)

        self.word_entry = ttk.Entry(word_frame, font=("Arial", 14), width=30)
        self.word_entry.grid(row=0, column=0, padx=(0, 10), sticky=(tk.W, tk.E))
        self.word_entry.bind('<Return>', lambda e: self.check_single_word())

        ttk.Button(
            word_frame,
            text="Check",
            command=self.check_single_word
        ).grid(row=0, column=1)

        # Result display for single word
        self.word_result_label = ttk.Label(
            main_frame,
            text="",
            font=("Arial", 11),
            foreground="blue"
        )
        self.word_result_label.grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=(0, 20))

        # Text checker
        ttk.Label(main_frame, text="Text check:", font=("Arial", 12, "bold")).grid(
            row=4, column=0, sticky=tk.W, pady=(0, 10)
        )

        # Text input
        text_input_frame = ttk.Frame(main_frame)
        text_input_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        text_input_frame.columnconfigure(0, weight=1)
        text_input_frame.rowconfigure(0, weight=1)

        self.text_input = scrolledtext.ScrolledText(
            text_input_frame,
            height=8,
            font=("Arial", 12),
            wrap=tk.WORD
        )
        self.text_input.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=3, pady=10)

        ttk.Button(
            button_frame,
            text="Check the text.",
            command=self.check_text_input
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Erase",
            command=self.clear_text
        ).pack(side=tk.LEFT)

        # Results display
        ttk.Label(main_frame, text="Result:", font=("Arial", 12, "bold")).grid(
            row=7, column=0, sticky=tk.W, pady=(20, 10)
        )

        result_frame = ttk.Frame(main_frame)
        result_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(8, weight=1)

        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            height=10,
            font=("Arial", 11),
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Status bar
        self.status_label = ttk.Label(
            main_frame,
            text=f" {len(self.malayalam_dict)} words available in the dictionary.",
            font=("Arial", 10),
            foreground="gray"
        )
        self.status_label.grid(row=9, column=0, columnspan=3, sticky=tk.W, pady=(10, 0))

    def check_single_word(self):
        """Check spelling of a single word"""
        word = self.word_entry.get().strip()
        if not word:
            self.word_result_label.config(text="Please type a word.", foreground="red")
            return

        is_correct, suggestions = self.check_word(word)

        if is_correct:
            self.word_result_label.config(
                text=f"✅ '{word}'- Correct spelling",
                foreground="green"
            )
        else:
            if suggestions:
                suggestion_text = ", ".join(suggestions[:3])
                self.word_result_label.config(
                    text=f"❌ '{word}' Incorrect spelling. Suggestions: {suggestion_text}",
                    foreground="red"
                )
            else:
                self.word_result_label.config(
                    text=f"❌ '{word}' Incorrect spelling. Suggestions not found.",
                    foreground="red"
                )

    def check_text_input(self):
        """Check spelling of entire text input"""
        text = self.text_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Warning", "Please enter text to check.")
            return

        results = self.check_text(text)
        self.display_results(results)

    def display_results(self, results: List[Tuple[str, bool, List[str]]]):
        """Display spell check results"""
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)

        correct_count = sum(1 for _, is_correct, _ in results if is_correct)
        total_count = len(results)
        error_count = total_count - correct_count

        # Summary
        summary = f"Total words: {total_count} | Okay: {correct_count} | Wrong: {error_count}\n"
        summary += "=" * 60 + "\n\n"
        self.result_text.insert(tk.END, summary)

        # Detailed results
        if error_count > 0:
            self.result_text.insert(tk.END, "Misspelled words:\n")
            self.result_text.insert(tk.END, "-" * 30 + "\n")

            for word, is_correct, suggestions in results:
                if not is_correct:
                    self.result_text.insert(tk.END, f"❌ {word}")
                    if suggestions:
                        self.result_text.insert(tk.END, f" → Instructions: {', '.join(suggestions[:3])}")
                    self.result_text.insert(tk.END, "\n")

            self.result_text.insert(tk.END, "\n")

        if correct_count > 0:
            self.result_text.insert(tk.END, "The right words:\n")
            self.result_text.insert(tk.END, "-" * 15 + "\n")
            correct_words = [word for word, is_correct, _ in results if is_correct]
            self.result_text.insert(tk.END, ", ".join(correct_words))

        self.result_text.config(state=tk.DISABLED)

    def clear_text(self):
        """Clear all text fields"""
        self.text_input.delete("1.0", tk.END)
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.config(state=tk.DISABLED)
        self.word_entry.delete(0, tk.END)
        self.word_result_label.config(text="")

    def run(self):
        """Start the application"""
        self.root.mainloop()


def main():
    """Main function to run the Malayalam Spell Checker"""
    try:
        app = MalayalamSpellChecker()
        app.run()
    except Exception as e:
        print(f"Error starting Malayalam Spell Checker: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()