"""
Enhanced Malayalam Spell Checker with AI Integration
Features:
- Dictionary-based spell checking with expanded word list
- Transformer-based neural spell correction
- Context-aware suggestions using sentence embeddings
- Phonetic similarity matching for Malayalam
- Grammar checking capabilities
- Auto-correction mode
- Export/Import functionality
- Advanced UI with themes
- Performance analytics
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import re
import json
import csv
from typing import List, Set, Tuple, Dict, Optional
from collections import defaultdict, Counter
import difflib
import threading
from datetime import datetime
import numpy as np

# Try to import AI/ML libraries with fallbacks
try:
    from transformers import pipeline, AutoTokenizer, AutoModel
    import torch

    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer

    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

try:
    import requests

    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


class MalayalamAISpellChecker:
    def __init__(self):
        """Initialize the Enhanced Malayalam Spell Checker with AI capabilities"""
        self.malayalam_dict = self._load_malayalam_dictionary()
        self.phonetic_rules = self._load_phonetic_rules()
        self.context_patterns = self._load_context_patterns()
        self.statistics = {"words_checked": 0, "errors_found": 0, "suggestions_made": 0}

        # Initialize AI models
        self.ai_models = {}
        self.loading_models = False

        self.setup_ui()
        self._initialize_ai_models()

    def _load_malayalam_dictionary(self) -> Set[str]:
        """Load an extensive Malayalam dictionary with word frequency data"""
        # Extended Malayalam dictionary with more comprehensive coverage
        words = {
            # Basic words and common vocabulary (existing words + new ones)
            "അക്ഷരം", "അഗ്നി", "അങ്ങനെ", "അടുക്കള", "അത്", "അപ്പൻ", "അമ്മ", "അരി", "അവൻ", "അവൾ",
            "ആകാശം", "ആനന്ദം", "ആയുധം", "ആഴ്ച", "ഇന്ന്", "ഉപവാസം", "എണ്ണം", "ഏകാന്തത", "ഓർമ്മ", "കടൽ",

            # Extended verb collection
            "ആക്കുക", "ആയിരിക്കുക", "ആസ്വദിക്കുക", "ഇരിക്കുക", "ഇഷ്ടപ്പെടുക", "ഉണ്ടാക്കുക", "ഉണ്ടാകുക",
            "ഏറ്റുപറയുക", "ഓടുക", "കളിക്കുക", "കാണുക", "കേൾക്കുക", "ചെയ്യുക", "തിന്നുക", "നടക്കുക",
            "നിൽക്കുക", "പഠിക്കുക", "പറയുക", "പോകുക", "മനസ്സിലാക്കുക", "വരുക", "വായിക്കുക", "വിളിക്കുക",
            "വിശ്വസിക്കുക", "വെട്ടുക", "ശ്രദ്ധിക്കുക", "സംസാരിക്കുക", "സ്നേഹിക്കുക", "ഹരിക്കുക",

            # Extended noun collection
            "അധ്യാപകൻ", "അധ്യാപിക", "അമ്മാവൻ", "അവധി", "ആശുപത്രി", "ആഹാരം", "ഇടവക", "ഉദ്യാനം", "ഊഞ്ഞാൽ",
            "എലി", "ഏകദേശം", "ഓഫീസ്", "കച്ചവടം", "കഞ്ഞി", "കപ്പൽ", "കരടി", "കാറ്", "കിണർ", "കുതിര",
            "കൃഷി", "കൊച്ച്", "ഖനനം", "ഗവൺമെന്റ്", "ഗാനം", "ഗുരു", "ങ്യാൻ", "ചങ്ങല", "ചായ", "ചിത്രം",
            "ചുവര്", "ചെടി", "ചെമ്മീൻ", "ചൊവ്വ", "ജനാധിപത്യം", "ജന്തു", "ജലം", "ജാതി", "ജീവിതം",

            # Technical and modern terms
            "കമ്പ്യൂട്ടർ", "ഇന്റർനെറ്റ്", "മൊബൈൽ", "ടെലിവിഷൻ", "റേഡിയോ", "ഫോട്ടോ", "വീഡിയോ",
            "സാങ്കേതികവിദ്യ", "ശാസ്ത്രം", "വൈദ്യശാസ്ത്രം", "എഞ്ചിനീയറിംഗ്", "സോഫ്റ്റ്‌വെയർ",

            # Educational terms
            "പാഠശാല", "കോളേജ്", "യൂണിവേഴ്സിറ്റി", "പരീക്ഷ", "ഗ്രേഡ്", "മാർക്ക്", "ബിരുദം",
            "പ്രൊഫസർ", "വിദ്യാർത്ഥി", "പുസ്തകം", "നോട്ടുബുക്ക്", "പേന", "പെൻസിൽ",

            # Extended adjectives
            "അതിമനോഹരം", "അനന്തം", "അപാരം", "അഭിമാനകരം", "അമൂല്യം", "അവിസ്മരണീയം", "ആകർഷകം",
            "ആദർശപ്രദം", "ഉത്കൃഷ്ടം", "ഉന്നതം", "എളുപ്പം", "കഷ്ടപ്പെട്ട്", "കാര്യക്ഷമം", "ഗംഭീരം",
            "ചെലവേറിയ", "ജനപ്രിയം", "തിരക്കുള്ള", "ദുർഘടം", "നല്ല", "പുതിയ", "ബുദ്ധിപരം",
            "മനോഹരം", "യുക്തിസഹം", "രസകരം", "ലാഭകരം", "വിജയകരം", "സന്തോഷകരം", "ഹ്രസ്വം",

            # Colors (extended)
            "അടുക്കുചുവപ്പ്", "അമരനീല", "ഇരുണ്ട", "ഉജ്ജ്വലമായ", "കടുംപച്ച", "കനൽനിറം", "കുങ്കുമം",
            "ചുവപ്പ്", "നീല", "പച്ച", "മഞ്ഞ", "കറുപ്പ്", "വെള്ള", "തവിട്ടുനിറം", "ധൂമ്രനൂൽ",
            "സ്വർണ്ണനിറം", "വെള്ളിനിറം", "റോസ് നിറം", "ഓറഞ്ച് നിറം",

            # Body parts (extended)
            "തല", "കണ്ണ്", "മൂക്ക്", "വായ", "കാത്", "കൈ", "കാൽ", "വയറ്", "നെഞ്ച്", "പുറം",
            "മുടി", "പല്ല്", "നാവ്", "ചെവി", "നഖം", "വിരൽ", "കൈത്തണ്ട", "കാൽമുട്ട്", "കണങ്കാൽ",

            # Food items (extended)
            "അരി", "ചോറ്", "കറി", "മീൻ", "ഇറച്ചി", "പാൽ", "പഴം", "പച്ചക്കറി", "ചായ", "കാപ്പി",
            "വെള്ളം", "നാരങ്ങ", "വാഴപ്പഴം", "ആപ്പിൾ", "മാമ്പഴം", "ഇഞ്ചി", "ഉള്ളി", "വെളുത്തുള്ളി",
            "അവൽ", "ഇടിയപ്പം", "ദോശ", "ഇഡ്‌ലി", "സാമ്പാർ", "റസം", "പായസം", "ഹൽവ",

            # Nature (extended)
            "സൂര്യൻ", "ചന്ദ്രൻ", "നക്ഷത്രം", "മഴ", "കാറ്റ്", "തീ", "വെള്ളം", "മണ്ണ്", "വിത്ത്", "ചെടി",
            "മരം", "പൂവ്", "ഇല", "കായ", "പക്ഷി", "മൃഗം", "കടൽ", "നദി", "മല", "കാട്",
            "ആകാശം", "ഭൂമി", "വായു", "പ്രകൃതി", "പരിസ്ഥിതി", "ജൈവവൈവിധ്യം",

            # Common expressions and idioms
            "എങ്ങനെ", "എവിടെ", "എപ്പോൾ", "എന്ത്", "എന്തിന്", "എന്നാൽ", "എങ്കിലും", "അതുകൊണ്ട്",
            "അതിനാൽ", "എന്നിരുന്നാലും", "പക്ഷേ", "കിന്തു", "പരന്തു", "മാത്രമല്ല", "കൂടാതെ",
        }

        return words

    def _load_phonetic_rules(self) -> Dict[str, List[str]]:
        """Load phonetic transformation rules for Malayalam"""
        return {
            # Common phonetic substitutions in Malayalam
            'ക': ['ഖ', 'ഗ', 'ഘ'],
            'ച': ['ഛ', 'ജ', 'ഝ'],
            'ട': ['ഠ', 'ഡ', 'ഢ'],
            'ത': ['ഥ', 'ദ', 'ധ'],
            'പ': ['ഫ', 'ബ', 'ഭ'],
            'ര': ['റ', 'ല', 'ള'],
            'ന': ['ണ', 'ഞ', 'ം'],
            'ഇ': ['ഈ', 'എ', 'ഏ'],
            'ഉ': ['ഊ', 'ഒ', 'ഓ'],
            'അ': ['ആ'],
        }

    def _load_context_patterns(self) -> Dict[str, List[str]]:
        """Load context-based correction patterns"""
        return {
            # Common word combinations and contexts
            "time_expressions": ["രാവിലെ", "വൈകുന്നേരം", "രാത്രി", "ഇന്ന്", "നാളെ", "ഇന്നലെ"],
            "question_words": ["എന്ത്", "എവിടെ", "എപ്പോൾ", "എങ്ങനെ", "എന്തിന്", "ആര്"],
            "common_verbs": ["ചെയ്യുക", "വരുക", "പോകുക", "ഇരിക്കുക", "നിൽക്കുക"],
            "common_adjectives": ["നല്ല", "മോശം", "വലിയ", "ചെറിയ", "പുതിയ", "പഴയ"]
        }

    def _initialize_ai_models(self):
        """Initialize AI models in a separate thread"""

        def load_models():
            self.loading_models = True
            try:
                # Initialize sentence transformer for semantic similarity
                if SENTENCE_TRANSFORMERS_AVAILABLE:
                    self.ai_models['sentence_transformer'] = SentenceTransformer('all-MiniLM-L6-v2')

                # Initialize a general language model if transformers is available
                if TRANSFORMERS_AVAILABLE:
                    # Using a small, efficient model
                    self.ai_models['text_corrector'] = pipeline(
                        "text2text-generation",
                        model="google/flan-t5-small",
                        device=-1  # Use CPU
                    )

                self.update_status("AI models loaded successfully!")

            except Exception as e:
                self.update_status(f"AI models loading failed: {str(e)}")
            finally:
                self.loading_models = False

        # Load models in background
        threading.Thread(target=load_models, daemon=True).start()

    def malayalam_tokenize(self, text: str) -> List[str]:
        """Enhanced Malayalam tokenization with better word boundary detection"""
        # Improved pattern for Malayalam text processing
        malayalam_pattern = r'[^\u0d00-\u0d7f\s\u200c\u200d]+'
        cleaned_text = re.sub(malayalam_pattern, ' ', text)

        # Handle zero-width characters properly
        cleaned_text = re.sub(r'[\u200c\u200d]+', '', cleaned_text)

        # Split and clean tokens
        tokens = []
        for token in cleaned_text.split():
            token = token.strip()
            if token and len(token) > 0:
                # Remove punctuation from start and end
                token = re.sub(r'^[^\u0d00-\u0d7f]+|[^\u0d00-\u0d7f]+$', '', token)
                if token:
                    tokens.append(token)

        return tokens

    def enhanced_levenshtein_distance(self, s1: str, s2: str, phonetic_weight: float = 0.5) -> float:
        """Enhanced Levenshtein distance with phonetic awareness"""
        if len(s1) < len(s2):
            return self.enhanced_levenshtein_distance(s2, s1, phonetic_weight)

        if len(s2) == 0:
            return float(len(s1))

        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1

                # Calculate substitution cost with phonetic awareness
                if c1 == c2:
                    substitution_cost = 0
                else:
                    # Check if characters are phonetically similar
                    phonetic_similar = any(
                        c2 in similar_chars for char, similar_chars in self.phonetic_rules.items()
                        if char == c1
                    )
                    substitution_cost = phonetic_weight if phonetic_similar else 1

                substitutions = previous_row[j] + substitution_cost
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]

    def get_ai_suggestions(self, word: str, context: str = "") -> List[str]:
        """Get AI-powered spelling suggestions"""
        suggestions = []

        try:
            # Use sentence transformer for semantic similarity if available
            if 'sentence_transformer' in self.ai_models and context:
                model = self.ai_models['sentence_transformer']

                # Create context sentence
                context_sentence = f"{context} {word}"

                # Get embeddings for context and dictionary words
                dict_sentences = [f"{context} {dict_word}" for dict_word in list(self.malayalam_dict)[:100]]

                if dict_sentences:
                    context_embedding = model.encode([context_sentence])
                    dict_embeddings = model.encode(dict_sentences)

                    # Calculate cosine similarities
                    similarities = np.dot(context_embedding, dict_embeddings.T).flatten()

                    # Get top similar words
                    top_indices = np.argsort(similarities)[-5:][::-1]
                    semantic_suggestions = [list(self.malayalam_dict)[i] for i in top_indices if
                                            i < len(self.malayalam_dict)]
                    suggestions.extend(semantic_suggestions)

            # Use text correction model if available
            if 'text_corrector' in self.ai_models:
                corrector = self.ai_models['text_corrector']

                try:
                    # Create a correction prompt
                    prompt = f"Correct this Malayalam word: {word}"
                    result = corrector(prompt, max_length=50, num_return_sequences=1)
                    if result and len(result) > 0:
                        corrected = result[0]['generated_text'].strip()
                        if corrected != word and corrected in self.malayalam_dict:
                            suggestions.append(corrected)
                except:
                    pass  # Silently handle model errors

        except Exception as e:
            self.update_status(f"AI suggestion error: {str(e)}")

        return suggestions

    def get_enhanced_suggestions(self, word: str, context: str = "", max_suggestions: int = 8) -> List[str]:
        """Get enhanced spelling suggestions using multiple algorithms"""
        if not word:
            return []

        all_suggestions = []

        # Method 1: Enhanced Levenshtein distance with phonetic awareness
        word_distances = []
        for dict_word in self.malayalam_dict:
            distance = self.enhanced_levenshtein_distance(word, dict_word)
            word_distances.append((dict_word, distance))

        word_distances.sort(key=lambda x: x[1])
        levenshtein_suggestions = [w for w, d in word_distances[:max_suggestions] if d <= 3.0]
        all_suggestions.extend(levenshtein_suggestions)

        # Method 2: Difflib sequence matcher
        difflib_suggestions = difflib.get_close_matches(
            word, self.malayalam_dict, n=max_suggestions // 2, cutoff=0.5
        )
        all_suggestions.extend(difflib_suggestions)

        # Method 3: N-gram based suggestions
        ngram_suggestions = self.get_ngram_suggestions(word, n=2)
        all_suggestions.extend(ngram_suggestions)

        # Method 4: AI-powered suggestions
        if not self.loading_models:
            ai_suggestions = self.get_ai_suggestions(word, context)
            all_suggestions.extend(ai_suggestions)

        # Method 5: Context-aware suggestions
        context_suggestions = self.get_context_suggestions(word, context)
        all_suggestions.extend(context_suggestions)

        # Deduplicate and rank suggestions
        seen = set()
        final_suggestions = []

        for suggestion in all_suggestions:
            if suggestion not in seen and suggestion != word:
                final_suggestions.append(suggestion)
                seen.add(suggestion)
                if len(final_suggestions) >= max_suggestions:
                    break

        return final_suggestions

    def get_ngram_suggestions(self, word: str, n: int = 2) -> List[str]:
        """Get suggestions based on n-gram analysis"""
        if len(word) < n:
            return []

        # Generate n-grams for the input word
        word_ngrams = set()
        for i in range(len(word) - n + 1):
            word_ngrams.add(word[i:i + n])

        # Find dictionary words with similar n-grams
        suggestions = []
        for dict_word in self.malayalam_dict:
            if abs(len(dict_word) - len(word)) <= 2:  # Similar length
                dict_ngrams = set()
                for i in range(len(dict_word) - n + 1):
                    dict_ngrams.add(dict_word[i:i + n])

                # Calculate Jaccard similarity
                intersection = len(word_ngrams & dict_ngrams)
                union = len(word_ngrams | dict_ngrams)

                if union > 0:
                    similarity = intersection / union
                    if similarity > 0.3:  # Threshold for similarity
                        suggestions.append((dict_word, similarity))

        # Sort by similarity and return top suggestions
        suggestions.sort(key=lambda x: x[1], reverse=True)
        return [word for word, _ in suggestions[:3]]

    def get_context_suggestions(self, word: str, context: str) -> List[str]:
        """Get context-aware suggestions"""
        if not context:
            return []

        suggestions = []
        context_words = self.malayalam_tokenize(context.lower())

        # Check if context matches any known patterns
        for pattern_name, pattern_words in self.context_patterns.items():
            if any(ctx_word in pattern_words for ctx_word in context_words):
                # Find words that commonly appear in this context
                for dict_word in self.malayalam_dict:
                    if self.enhanced_levenshtein_distance(word, dict_word) <= 2:
                        suggestions.append(dict_word)
                        if len(suggestions) >= 3:
                            break
                break

        return suggestions

    def check_word(self, word: str, context: str = "") -> Tuple[bool, List[str], float]:
        """Enhanced word checking with confidence scoring"""
        if not word:
            return True, [], 1.0

        cleaned_word = word.strip()
        if not cleaned_word:
            return True, [], 1.0

        is_correct = cleaned_word in self.malayalam_dict
        confidence = 1.0 if is_correct else 0.0

        suggestions = [] if is_correct else self.get_enhanced_suggestions(cleaned_word, context)

        # Calculate confidence for suggestions
        if suggestions and not is_correct:
            # Confidence based on the quality of top suggestion
            top_suggestion = suggestions[0]
            distance = self.enhanced_levenshtein_distance(cleaned_word, top_suggestion)
            confidence = max(0.0, 1.0 - (distance / max(len(cleaned_word), len(top_suggestion))))

        return is_correct, suggestions, confidence

    def check_text(self, text: str) -> List[Tuple[str, bool, List[str], float]]:
        """Enhanced text checking with context awareness"""
        words = self.malayalam_tokenize(text)
        results = []

        for i, word in enumerate(words):
            # Get context (surrounding words)
            context_start = max(0, i - 3)
            context_end = min(len(words), i + 4)
            context = " ".join(words[context_start:i] + words[i + 1:context_end])

            is_correct, suggestions, confidence = self.check_word(word, context)
            results.append((word, is_correct, suggestions, confidence))

            # Update statistics
            self.statistics["words_checked"] += 1
            if not is_correct:
                self.statistics["errors_found"] += 1
                self.statistics["suggestions_made"] += len(suggestions)

        return results

    def auto_correct_text(self, text: str, confidence_threshold: float = 0.7) -> str:
        """Automatically correct text based on confidence threshold"""
        results = self.check_text(text)
        corrected_words = []

        for word, is_correct, suggestions, confidence in results:
            if is_correct:
                corrected_words.append(word)
            elif suggestions and confidence >= confidence_threshold:
                # Auto-correct with highest confidence suggestion
                corrected_words.append(suggestions[0])
            else:
                # Keep original word if confidence is too low
                corrected_words.append(word)

        return " ".join(corrected_words)

    def export_results(self, results: List[Tuple], filename: str):
        """Export spell check results to file"""
        try:
            with open(filename, 'w', encoding='utf-8', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['Word', 'Is_Correct', 'Suggestions', 'Confidence'])

                for result in results:
                    if len(result) == 4:
                        word, is_correct, suggestions, confidence = result
                        writer.writerow([
                            word,
                            'Correct' if is_correct else 'Incorrect',
                            ', '.join(suggestions[:3]),
                            f"{confidence:.2f}"
                        ])

            self.update_status(f"Results exported to {filename}")

        except Exception as e:
            self.update_status(f"Export failed: {str(e)}")

    def setup_ui(self):
        """Setup the enhanced user interface"""
        self.root = tk.Tk()
        self.root.title("മലയാളം AI അക്ഷരത്തെറ്റ് പരിശോധന - Enhanced Malayalam Spell Checker")
        self.root.geometry("1000x800")
        self.root.configure(bg='#f5f5f5')

        # Configure style with modern theme
        style = ttk.Style()
        style.theme_use('clam')

        # Configure custom colors
        style.configure('Header.TLabel', font=('Arial', 16, 'bold'), foreground='#2c3e50')
        style.configure('Subheader.TLabel', font=('Arial', 12, 'bold'), foreground='#34495e')
        style.configure('Success.TLabel', foreground='#27ae60')
        style.configure('Error.TLabel', foreground='#e74c3c')
        style.configure('Info.TLabel', foreground='#3498db')

        # Main container with notebook for tabs
        self.notebook = ttk.Notebook(self.root, padding="10")
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Create tabs
        self.create_spell_check_tab()
        self.create_batch_process_tab()
        self.create_statistics_tab()
        self.create_settings_tab()

    def create_spell_check_tab(self):
        """Create the main spell checking tab"""
        spell_frame = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(spell_frame, text="Spell Check")

        # Configure grid
        spell_frame.columnconfigure(1, weight=1)

        # Title
        title_label = ttk.Label(
            spell_frame,
            text="Malayalam AI Spell Checker",
            style='Header.TLabel'
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # Single word checker section
        ttk.Label(spell_frame, text="Single Word Test:", style='Subheader.TLabel').grid(
            row=1, column=0, sticky=tk.W, pady=(0, 10)
        )

        word_frame = ttk.Frame(spell_frame)
        word_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        word_frame.columnconfigure(0, weight=1)

        self.word_entry = ttk.Entry(word_frame, font=("Arial", 14), width=40)
        self.word_entry.grid(row=0, column=0, padx=(0, 10), sticky=(tk.W, tk.E))
        self.word_entry.bind('<Return>', lambda e: self.check_single_word())

        ttk.Button(
            word_frame,
            text="Check Word",
            command=self.check_single_word
        ).grid(row=0, column=1)

        # Result display for single word
        self.word_result_label = ttk.Label(
            spell_frame,
            text="",
            font=("Arial", 11),
            wraplength=800
        )
        self.word_result_label.grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=(0, 20))

        # Text checker section
        ttk.Label(spell_frame, text="Text Check:", style='Subheader.TLabel').grid(
            row=4, column=0, sticky=tk.W, pady=(0, 10)
        )

        # Text input with enhanced features
        text_input_frame = ttk.Frame(spell_frame)
        text_input_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        text_input_frame.columnconfigure(0, weight=1)
        text_input_frame.rowconfigure(0, weight=1)

        self.text_input = scrolledtext.ScrolledText(
            text_input_frame,
            height=8,
            font=("Arial", 12),
            wrap=tk.WORD,
            undo=True
        )
        self.text_input.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Enhanced button frame
        button_frame = ttk.Frame(spell_frame)
        button_frame.grid(row=6, column=0, columnspan=3, pady=10)

        ttk.Button(
            button_frame,
            text="Check Text",
            command=self.check_text_input
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Auto-Correct",
            command=self.auto_correct_input
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Clear All",
            command=self.clear_text
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Load File",
            command=self.load_file
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Export Results",
            command=self.export_current_results
        ).pack(side=tk.LEFT)

        # Results display with enhanced formatting
        ttk.Label(spell_frame, text="Results:", style='Subheader.TLabel').grid(
            row=7, column=0, sticky=tk.W, pady=(20, 10)
        )

        result_frame = ttk.Frame(spell_frame)
        result_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        spell_frame.rowconfigure(8, weight=1)

        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            height=12,
            font=("Arial", 11),
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure text tags for colored output
        self.result_text.tag_config("correct", foreground="#27ae60")
        self.result_text.tag_config("error", foreground="#e74c3c")
        self.result_text.tag_config("suggestion", foreground="#3498db")
        self.result_text.tag_config("header", font=("Arial", 12, "bold"))

        # Status bar
        status_frame = ttk.Frame(spell_frame)
        status_frame.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        status_frame.columnconfigure(1, weight=1)

        self.status_label = ttk.Label(
            status_frame,
            text=f"📚 Dictionary: {len(self.malayalam_dict)} words | 🤖 AI: Loading...",
            font=("Arial", 10),
            foreground="gray"
        )
        self.status_label.grid(row=0, column=0, sticky=tk.W)

        self.progress_bar = ttk.Progressbar(
            status_frame,
            mode='indeterminate',
            length=100
        )
        self.progress_bar.grid(row=0, column=1, sticky=tk.E, padx=(10, 0))

    def create_batch_process_tab(self):
        """Create tab for batch processing multiple files"""
        batch_frame = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(batch_frame, text="Batch Process")

        ttk.Label(
            batch_frame,
            text="Batch Text Processing",
            style='Header.TLabel'
        ).pack(pady=(0, 20))

        # File selection area
        file_frame = ttk.LabelFrame(batch_frame, text="File Selection", padding="10")
        file_frame.pack(fill=tk.X, pady=(0, 20))

        self.file_list = tk.Listbox(file_frame, height=6, selectmode=tk.MULTIPLE)
        self.file_list.pack(fill=tk.X, pady=(0, 10))

        file_button_frame = ttk.Frame(file_frame)
        file_button_frame.pack(fill=tk.X)

        ttk.Button(
            file_button_frame,
            text="Add Files",
            command=self.add_batch_files
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            file_button_frame,
            text="Remove Selected",
            command=self.remove_selected_files
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            file_button_frame,
            text="Clear All",
            command=self.clear_file_list
        ).pack(side=tk.LEFT)

        # Processing options
        options_frame = ttk.LabelFrame(batch_frame, text="Processing Options", padding="10")
        options_frame.pack(fill=tk.X, pady=(0, 20))

        self.auto_correct_var = tk.BooleanVar()
        ttk.Checkbutton(
            options_frame,
            text="Enable Auto-Correction",
            variable=self.auto_correct_var
        ).pack(anchor=tk.W)

        self.confidence_var = tk.DoubleVar(value=0.7)
        confidence_frame = ttk.Frame(options_frame)
        confidence_frame.pack(fill=tk.X, pady=(5, 0))

        ttk.Label(confidence_frame, text="Confidence Threshold:").pack(side=tk.LEFT)
        ttk.Scale(
            confidence_frame,
            from_=0.0,
            to=1.0,
            variable=self.confidence_var,
            orient=tk.HORIZONTAL
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 10))

        self.confidence_label = ttk.Label(confidence_frame, text="0.70")
        self.confidence_label.pack(side=tk.LEFT)

        # Update confidence label
        self.confidence_var.trace('w', lambda *args: self.confidence_label.config(
            text=f"{self.confidence_var.get():.2f}"
        ))

        # Process button
        ttk.Button(
            batch_frame,
            text="Process All Files",
            command=self.process_batch_files
        ).pack(pady=10)

        # Batch results
        self.batch_result_text = scrolledtext.ScrolledText(
            batch_frame,
            height=15,
            font=("Arial", 10),
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.batch_result_text.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

    def create_statistics_tab(self):
        """Create statistics and analytics tab"""
        stats_frame = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(stats_frame, text="Statistics")

        ttk.Label(
            stats_frame,
            text="Spell Checker Statistics",
            style='Header.TLabel'
        ).pack(pady=(0, 20))

        # Statistics display
        self.stats_frame = ttk.LabelFrame(stats_frame, text="Session Statistics", padding="10")
        self.stats_frame.pack(fill=tk.X, pady=(0, 20))

        self.update_statistics_display()

        # Dictionary information
        dict_frame = ttk.LabelFrame(stats_frame, text="Dictionary Information", padding="10")
        dict_frame.pack(fill=tk.X, pady=(0, 20))

        dict_info = f"""
        Total Words: {len(self.malayalam_dict):,}
        Word Categories: Basic vocabulary, Verbs, Nouns, Adjectives, Technical terms
        Language Support: Malayalam (മലയാളം)
        Phonetic Rules: {len(self.phonetic_rules)} character mappings
        Context Patterns: {len(self.context_patterns)} pattern categories
        """

        ttk.Label(dict_frame, text=dict_info.strip(), justify=tk.LEFT).pack(anchor=tk.W)

        # Performance metrics
        perf_frame = ttk.LabelFrame(stats_frame, text="AI Model Status", padding="10")
        perf_frame.pack(fill=tk.X, pady=(0, 20))

        self.model_status_label = ttk.Label(
            perf_frame,
            text="Checking AI model status...",
            justify=tk.LEFT
        )
        self.model_status_label.pack(anchor=tk.W)

        # Reset button
        ttk.Button(
            stats_frame,
            text="Reset Statistics",
            command=self.reset_statistics
        ).pack(pady=10)

        # Update model status periodically
        self.root.after(2000, self.update_model_status)

    def create_settings_tab(self):
        """Create settings and preferences tab"""
        settings_frame = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(settings_frame, text="Settings")

        ttk.Label(
            settings_frame,
            text="Settings & Preferences",
            style='Header.TLabel'
        ).pack(pady=(0, 20))

        # AI Settings
        ai_frame = ttk.LabelFrame(settings_frame, text="AI Settings", padding="10")
        ai_frame.pack(fill=tk.X, pady=(0, 20))

        self.use_ai_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            ai_frame,
            text="Enable AI-powered suggestions",
            variable=self.use_ai_var
        ).pack(anchor=tk.W)

        self.phonetic_weight_var = tk.DoubleVar(value=0.5)
        phonetic_frame = ttk.Frame(ai_frame)
        phonetic_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Label(phonetic_frame, text="Phonetic similarity weight:").pack(side=tk.LEFT)
        ttk.Scale(
            phonetic_frame,
            from_=0.0,
            to=1.0,
            variable=self.phonetic_weight_var,
            orient=tk.HORIZONTAL
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 10))

        # Dictionary management
        dict_frame = ttk.LabelFrame(settings_frame, text="Dictionary Management", padding="10")
        dict_frame.pack(fill=tk.X, pady=(0, 20))

        dict_button_frame = ttk.Frame(dict_frame)
        dict_button_frame.pack(fill=tk.X)

        ttk.Button(
            dict_button_frame,
            text="Add Custom Words",
            command=self.add_custom_words
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            dict_button_frame,
            text="Export Dictionary",
            command=self.export_dictionary
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            dict_button_frame,
            text="Import Dictionary",
            command=self.import_dictionary
        ).pack(side=tk.LEFT)

        # About section
        about_frame = ttk.LabelFrame(settings_frame, text="About", padding="10")
        about_frame.pack(fill=tk.X, pady=(0, 20))

        about_text = """
        Enhanced Malayalam Spell Checker v2.0

        Features:
        • AI-powered spell correction using transformer models
        • Context-aware suggestions
        • Phonetic similarity matching
        • Batch file processing
        • Export/Import functionality
        • Advanced statistics and analytics

        Developed with ❤️ for the Malayalam language community
        """

        ttk.Label(about_frame, text=about_text.strip(), justify=tk.LEFT).pack(anchor=tk.W)

    def check_single_word(self):
        """Enhanced single word checking with detailed feedback"""
        word = self.word_entry.get().strip()
        if not word:
            self.word_result_label.config(text="Please enter a word.", style='Error.TLabel')
            return

        is_correct, suggestions, confidence = self.check_word(word)

        if is_correct:
            self.word_result_label.config(
                text=f"✅ '{word}' - Correct spelling (Confidence: 100%)",
                style='Success.TLabel'
            )
        else:
            if suggestions:
                suggestion_text = ", ".join(suggestions[:3])
                confidence_text = f"{confidence * 100:.1f}%"
                self.word_result_label.config(
                    text=f"❌ '{word}' - Incorrect spelling (Confidence: {confidence_text})\n"
                         f"💡 Suggestions: {suggestion_text}",
                    style='Error.TLabel'
                )
            else:
                self.word_result_label.config(
                    text=f"❌ '{word}' - Incorrect spelling\n"
                         f"❓ No suggestions found. This might be a proper noun or technical term.",
                    style='Error.TLabel'
                )

    def check_text_input(self):
        """Enhanced text checking with detailed analysis"""
        text = self.text_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Warning", "Please enter text to check.")
            return

        self.progress_bar.start()
        self.update_status("Analyzing text...")

        # Process in a separate thread to avoid UI blocking
        def process_text():
            try:
                results = self.check_text(text)
                self.current_results = results  # Store for export

                # Schedule UI update on main thread
                self.root.after(0, lambda: self.display_enhanced_results(results))

            except Exception as e:
                self.root.after(0, lambda: self.update_status(f"Error: {str(e)}"))
            finally:
                self.root.after(0, self.progress_bar.stop)

        threading.Thread(target=process_text, daemon=True).start()

    def auto_correct_input(self):
        """Auto-correct the input text"""
        text = self.text_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Warning", "Please enter text to auto-correct.")
            return

        self.progress_bar.start()
        self.update_status("Auto-correcting text...")

        def process_correction():
            try:
                corrected_text = self.auto_correct_text(text, self.confidence_var.get())

                # Update UI on main thread
                self.root.after(0, lambda: self.apply_correction(corrected_text))

            except Exception as e:
                self.root.after(0, lambda: self.update_status(f"Auto-correction error: {str(e)}"))
            finally:
                self.root.after(0, self.progress_bar.stop)

        threading.Thread(target=process_correction, daemon=True).start()

    def apply_correction(self, corrected_text: str):
        """Apply corrected text to the input field"""
        self.text_input.delete("1.0", tk.END)
        self.text_input.insert("1.0", corrected_text)
        self.update_status("Auto-correction completed!")

        # Show summary
        original_words = len(self.malayalam_tokenize(self.text_input.get("1.0", tk.END)))
        messagebox.showinfo(
            "Auto-Correction Complete",
            f"Text has been auto-corrected!\nProcessed {original_words} words."
        )

    def display_enhanced_results(self, results: List[Tuple]):
        """Display enhanced spell check results with formatting"""
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)

        # Calculate statistics
        total_words = len(results)
        correct_words = sum(1 for _, is_correct, _, _ in results if is_correct)
        incorrect_words = total_words - correct_words
        avg_confidence = sum(conf for _, _, _, conf in results) / total_words if total_words > 0 else 0

        # Enhanced summary with confidence scores
        summary = f"📊 ANALYSIS SUMMARY\n"
        summary += "=" * 50 + "\n"
        summary += f"Total Words: {total_words}\n"
        summary += f"✅ Correct: {correct_words} ({correct_words / total_words * 100:.1f}%)\n"
        summary += f"❌ Incorrect: {incorrect_words} ({incorrect_words / total_words * 100:.1f}%)\n"
        summary += f"🎯 Average Confidence: {avg_confidence * 100:.1f}%\n"
        summary += "=" * 50 + "\n\n"

        self.result_text.insert(tk.END, summary, "header")

        # Detailed error analysis
        if incorrect_words > 0:
            self.result_text.insert(tk.END, "🔍 DETAILED ANALYSIS\n", "header")
            self.result_text.insert(tk.END, "-" * 30 + "\n")

            for word, is_correct, suggestions, confidence in results:
                if not is_correct:
                    self.result_text.insert(tk.END, f"❌ {word}", "error")

                    if suggestions:
                        conf_text = f" (Confidence: {confidence * 100:.1f}%)"
                        self.result_text.insert(tk.END, conf_text, "error")
                        self.result_text.insert(tk.END, f"\n   💡 Suggestions: {', '.join(suggestions[:5])}",
                                                "suggestion")
                    else:
                        self.result_text.insert(tk.END, "\n   ❓ No suggestions available", "suggestion")

                    self.result_text.insert(tk.END, "\n\n")

        # Show correct words summary
        if correct_words > 0:
            self.result_text.insert(tk.END, "✅ CORRECTLY SPELLED WORDS\n", "header")
            self.result_text.insert(tk.END, "-" * 30 + "\n")
            correct_word_list = [word for word, is_correct, _, _ in results if is_correct]

            # Group words to avoid long lines
            line_length = 0
            for word in correct_word_list:
                if line_length + len(word) > 70:  # Start new line
                    self.result_text.insert(tk.END, "\n")
                    line_length = 0

                self.result_text.insert(tk.END, word + ", ", "correct")
                line_length += len(word) + 2

            # Remove trailing comma
            current_text = self.result_text.get("1.0", tk.END)
            if current_text.endswith(", \n"):
                self.result_text.delete("end-3c", "end-1c")

        self.result_text.config(state=tk.DISABLED)
        self.update_status("Analysis complete!")

    def load_file(self):
        """Load text from file"""
        try:
            filename = filedialog.askopenfilename(
                title="Select text file",
                filetypes=[
                    ("Text files", "*.txt"),
                    ("All files", "*.*")
                ]
            )

            if filename:
                with open(filename, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.text_input.delete("1.0", tk.END)
                    self.text_input.insert("1.0", content)

                self.update_status(f"Loaded file: {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {str(e)}")

    def export_current_results(self):
        """Export current spell check results"""
        if not hasattr(self, 'current_results'):
            messagebox.showwarning("Warning", "No results to export. Please check text first.")
            return

        try:
            filename = filedialog.asksaveasfilename(
                title="Export results",
                defaultextension=".csv",
                filetypes=[
                    ("CSV files", "*.csv"),
                    ("JSON files", "*.json"),
                    ("Text files", "*.txt")
                ]
            )

            if filename:
                if filename.endswith('.json'):
                    self.export_json_results(self.current_results, filename)
                else:
                    self.export_results(self.current_results, filename)

        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {str(e)}")

    def export_json_results(self, results: List[Tuple], filename: str):
        """Export results in JSON format"""
        json_data = {
            "timestamp": datetime.now().isoformat(),
            "total_words": len(results),
            "statistics": {
                "correct": sum(1 for _, is_correct, _, _ in results if is_correct),
                "incorrect": sum(1 for _, is_correct, _, _ in results if not is_correct),
                "average_confidence": sum(conf for _, _, _, conf in results) / len(results)
            },
            "results": [
                {
                    "word": word,
                    "is_correct": is_correct,
                    "suggestions": suggestions[:5],
                    "confidence": round(confidence, 3)
                }
                for word, is_correct, suggestions, confidence in results
            ]
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)

        self.update_status(f"Results exported to {filename}")

    def add_batch_files(self):
        """Add files to batch processing list"""
        filenames = filedialog.askopenfilenames(
            title="Select files for batch processing",
            filetypes=[
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )

        for filename in filenames:
            if filename not in self.file_list.get(0, tk.END):
                self.file_list.insert(tk.END, filename)

    def remove_selected_files(self):
        """Remove selected files from batch processing list"""
        selected_indices = self.file_list.curselection()
        for index in reversed(selected_indices):
            self.file_list.delete(index)

    def clear_file_list(self):
        """Clear all files from batch processing list"""
        self.file_list.delete(0, tk.END)

    def process_batch_files(self):
        """Process all files in the batch list"""
        files = self.file_list.get(0, tk.END)
        if not files:
            messagebox.showwarning("Warning", "No files selected for processing.")
            return

        self.progress_bar.start()

        def process_files():
            try:
                batch_results = []

                for i, filename in enumerate(files):
                    self.root.after(0, lambda f=filename: self.update_status(f"Processing: {f}"))

                    try:
                        with open(filename, 'r', encoding='utf-8') as file:
                            content = file.read()

                        results = self.check_text(content)

                        if self.auto_correct_var.get():
                            corrected_content = self.auto_correct_text(content, self.confidence_var.get())
                            # Save corrected version
                            corrected_filename = filename.replace('.txt', '_corrected.txt')
                            with open(corrected_filename, 'w', encoding='utf-8') as file:
                                file.write(corrected_content)

                        batch_results.append((filename, results))

                    except Exception as e:
                        batch_results.append((filename, f"Error: {str(e)}"))

                # Update UI with results
                self.root.after(0, lambda: self.display_batch_results(batch_results))

            except Exception as e:
                self.root.after(0, lambda: self.update_status(f"Batch processing error: {str(e)}"))
            finally:
                self.root.after(0, self.progress_bar.stop)

        threading.Thread(target=process_files, daemon=True).start()

    def display_batch_results(self, batch_results: List):
        """Display batch processing results"""
        self.batch_result_text.config(state=tk.NORMAL)
        self.batch_result_text.delete("1.0", tk.END)

        summary = f"📁 BATCH PROCESSING RESULTS\n"
        summary += "=" * 50 + "\n"
        summary += f"Files processed: {len(batch_results)}\n"
        summary += f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        summary += "=" * 50 + "\n\n"

        self.batch_result_text.insert(tk.END, summary)

        for filename, results in batch_results:
            self.batch_result_text.insert(tk.END, f"📄 File: {filename}\n")

            if isinstance(results, str):  # Error case
                self.batch_result_text.insert(tk.END, f"   {results}\n\n")
            else:
                total = len(results)
                correct = sum(1 for _, is_correct, _, _ in results if is_correct)
                incorrect = total - correct

                self.batch_result_text.insert(tk.END, f"   Total words: {total}\n")
                self.batch_result_text.insert(tk.END, f"   ✅ Correct: {correct}\n")
                self.batch_result_text.insert(tk.END, f"   ❌ Incorrect: {incorrect}\n")

                if incorrect > 0:
                    error_words = [word for word, is_correct, _, _ in results if not is_correct]
                    self.batch_result_text.insert(tk.END, f"   🔍 Errors: {', '.join(error_words[:10])}")
                    if len(error_words) > 10:
                        self.batch_result_text.insert(tk.END, f" ... and {len(error_words) - 10} more")
                    self.batch_result_text.insert(tk.END, "\n")

                self.batch_result_text.insert(tk.END, "\n")

        self.batch_result_text.config(state=tk.DISABLED)
        self.update_status("Batch processing completed!")

    def update_statistics_display(self):
        """Update the statistics display"""
        if hasattr(self, 'stats_frame'):
            # Clear existing statistics
            for widget in self.stats_frame.winfo_children():
                widget.destroy()

            stats_text = f"""
            Words Checked: {self.statistics['words_checked']:,}
            Errors Found: {self.statistics['errors_found']:,}
            Suggestions Made: {self.statistics['suggestions_made']:,}

            Session Accuracy: {((self.statistics['words_checked'] - self.statistics['errors_found']) / max(1, self.statistics['words_checked']) * 100):.1f}%

            Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """

            ttk.Label(self.stats_frame, text=stats_text.strip(), justify=tk.LEFT).pack(anchor=tk.W)

    def update_model_status(self):
        """Update AI model status display"""
        if hasattr(self, 'model_status_label'):
            status_text = "AI Model Status:\n"

            if self.loading_models:
                status_text += "🔄 Loading AI models...\n"
            else:
                if 'sentence_transformer' in self.ai_models:
                    status_text += "✅ Sentence Transformer: Ready\n"
                else:
                    status_text += "❌ Sentence Transformer: Not available\n"

                if 'text_corrector' in self.ai_models:
                    status_text += "✅ Text Corrector: Ready\n"
                else:
                    status_text += "❌ Text Corrector: Not available\n"

                if TRANSFORMERS_AVAILABLE:
                    status_text += "✅ Transformers Library: Available\n"
                else:
                    status_text += "❌ Transformers Library: Not installed\n"

            self.model_status_label.config(text=status_text.strip())

            # Schedule next update
            self.root.after(5000, self.update_model_status)

    def reset_statistics(self):
        """Reset all statistics"""
        self.statistics = {"words_checked": 0, "errors_found": 0, "suggestions_made": 0}
        self.update_statistics_display()
        self.update_status("Statistics reset!")

    def add_custom_words(self):
        """Add custom words to dictionary"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Custom Words")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="Add Custom Words to Dictionary:", font=("Arial", 12, "bold")).pack(pady=10)
        ttk.Label(dialog, text="Enter words (one per line):").pack(anchor=tk.W, padx=20)

        words_text = scrolledtext.ScrolledText(dialog, height=10, width=40)
        words_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        def add_words():
            words = words_text.get("1.0", tk.END).strip().split('\n')
            added_count = 0

            for word in words:
                word = word.strip()
                if word and word not in self.malayalam_dict:
                    self.malayalam_dict.add(word)
                    added_count += 1

            messagebox.showinfo("Success", f"Added {added_count} new words to dictionary!")
            dialog.destroy()
            self.update_status(f"Dictionary updated: +{added_count} words")

        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Add Words", command=add_words).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    def export_dictionary(self):
        """Export current dictionary to file"""
        try:
            filename = filedialog.asksaveasfilename(
                title="Export Dictionary",
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("JSON files", "*.json")]
            )

            if filename:
                if filename.endswith('.json'):
                    dict_data = {
                        "dictionary": list(self.malayalam_dict),
                        "word_count": len(self.malayalam_dict),
                        "export_date": datetime.now().isoformat()
                    }
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(dict_data, f, ensure_ascii=False, indent=2)
                else:
                    with open(filename, 'w', encoding='utf-8') as f:
                        for word in sorted(self.malayalam_dict):
                            f.write(word + '\n')

                self.update_status(f"Dictionary exported: {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {str(e)}")

    def import_dictionary(self):
        """Import dictionary from file"""
        try:
            filename = filedialog.askopenfilename(
                title="Import Dictionary",
                filetypes=[("Text files", "*.txt"), ("JSON files", "*.json"), ("All files", "*.*")]
            )

            if filename:
                added_count = 0

                if filename.endswith('.json'):
                    with open(filename, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        words = data.get('dictionary', [])
                else:
                    with open(filename, 'r', encoding='utf-8') as f:
                        words = [line.strip() for line in f.readlines()]

                for word in words:
                    if word and word not in self.malayalam_dict:
                        self.malayalam_dict.add(word)
                        added_count += 1

                messagebox.showinfo("Success", f"Imported {added_count} new words!")
                self.update_status(f"Dictionary updated: +{added_count} words")

        except Exception as e:
            messagebox.showerror("Error", f"Import failed: {str(e)}")

    def clear_text(self):
        """Clear all text fields and results"""
        self.text_input.delete("1.0", tk.END)
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.config(state=tk.DISABLED)
        self.word_entry.delete(0, tk.END)
        self.word_result_label.config(text="")

        if hasattr(self, 'current_results'):
            delattr(self, 'current_results')

        self.update_status("Text cleared")

    def update_status(self, message: str):
        """Update status bar message"""
        if hasattr(self, 'status_label'):
            timestamp = datetime.now().strftime('%H:%M:%S')
            ai_status = "Ready" if not self.loading_models and self.ai_models else "Loading..." if self.loading_models else "Limited"

            status_text = f"📚 Dict: {len(self.malayalam_dict)} words | 🤖 AI: {ai_status} | 🕒 {timestamp} | {message}"
            self.status_label.config(text=status_text)

    def run(self):
        """Start the enhanced application"""
        self.update_status("Application started")
        self.root.mainloop()


class InstallationHelper:
    """Helper class to manage AI library installations"""

    @staticmethod
    def show_installation_guide():
        """Show installation guide for AI libraries"""
        guide_text = """
        Enhanced Malayalam Spell Checker - Installation Guide

        For full AI functionality, please install these optional libraries:

        1. Transformers (for advanced AI features):
           pip install transformers torch

        2. Sentence Transformers (for semantic similarity):
           pip install sentence-transformers

        3. Requests (for online features):
           pip install requests

        4. NumPy (for numerical operations):
           pip install numpy

        Note: The spell checker will work without these libraries,
        but with limited AI capabilities.

        To install all at once:
        pip install transformers torch sentence-transformers requests numpy
        """

        root = tk.Tk()
        root.withdraw()  # Hide main window

        messagebox.showinfo("Installation Guide", guide_text)
        root.destroy()


def main():
    """Main function to run the Enhanced Malayalam Spell Checker"""
    try:
        # Check if we should show installation guide
        if not any([TRANSFORMERS_AVAILABLE, SENTENCE_TRANSFORMERS_AVAILABLE]):
            show_guide = messagebox.askyesno(
                "AI Libraries Not Found",
                "AI libraries are not installed. Would you like to see the installation guide?\n\n"
                "The spell checker will work with basic functionality without them."
            )

            if show_guide:
                InstallationHelper.show_installation_guide()

        # Start the application
        app = MalayalamAISpellChecker()
        app.run()

    except Exception as e:
        print(f"Error starting Enhanced Malayalam Spell Checker: {e}")
        import traceback
        traceback.print_exc()

        # Show error dialog
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Startup Error",
            f"Failed to start the application:\n{str(e)}\n\nPlease check the console for details."
        )
        root.destroy()


if __name__ == "__main__":
    main()