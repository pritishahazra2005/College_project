import tkinter as tk
from tkinter import ttk, simpledialog, messagebox, scrolledtext
import google.generativeai as genai

model = None

def setup_api_popup():
    global model
    api_key = simpledialog.askstring("Google Gemini API", "Enter your Google Generative AI API Key:")
    if not api_key:
        messagebox.showerror("Key Required", "You must enter an API key to proceed.")
        return None
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        return model
    except Exception as e:
        messagebox.showerror("API Configuration Error", f"Failed to configure API: {e}. Please check your key.")
        return None

def generate_career_pathway(model_instance, career_goal, skills):
    if model_instance is None:
        return "Error: Gemini model not initialized. Please provide a valid API key."
    user_skills = [s.strip() for s in skills.split(',') if s.strip()]
    result = ""
    result += "--- Skill Importance Analysis ---\n"
    skill_scores = {}
    for skill in user_skills:
        prompt = f"For the career goal '{career_goal}', how important is the skill '{skill}' on a scale of 0 to 10? Just give a number."
        try:
            response = model_instance.generate_content(prompt)
            score_text = response.text.strip()
            score_value = int(''.join(filter(str.isdigit, score_text)) or "0")
            skill_scores[skill] = min(score_value, 10)
        except Exception as e:
            skill_scores[skill] = 0
            result += f"Warning: Could not get importance for '{skill}' due to API error: {e}\n"
    for skill, val in skill_scores.items():
        result += f"- {skill}: {val}/10\n"
    result += "---------------------------------\n\n"
    roadmap_prompt = (
        f"As a career coach, help a student become a {career_goal}. Their known skills are: {', '.join(user_skills)}. "
        f"Based on these, suggest a learning roadmap in 5–7 stages with topic names, importance, and resources."
    )
    result += "--- Career Pathway Roadmap ---\n"
    try:
        roadmap_response = model_instance.generate_content(roadmap_prompt)
        result += f"{roadmap_response.text}\n"
    except Exception as e:
        result += f"\nError generating roadmap: {e}\n"
    return result

def main_tkinter_ui():
    root = tk.Tk()
    root.title("Agentic AI Course Pathway")
    root.geometry("780x720")
    root.configure(bg="#eff6fc")
    root.resizable(False, False)

    # --- Main Header ---
    header = tk.Label(root, text="🎓 Agentic AI Course Pathway",
                      font=("Segoe UI", 22, "bold"),
                      bg="#3379c7", fg="#f3f7fa", pady=16)
    header.pack(fill="x")

    desc = tk.Label(root, text="Get a personalized roadmap, quiz, and skill analysis for your chosen tech career.",
                    font=("Segoe UI", 12), bg="#eff6fc", fg="#262b36")
    desc.pack(pady=(3, 22))

    card = tk.Frame(root, bg="#fafdff", bd=0, highlightthickness=1, highlightbackground="#94bce7")
    card.pack(padx=32, pady=(0, 10), fill="x")

    # -- Top Section: Career/Skills --
    option_frame = tk.Frame(card, bg="#fafdff")
    option_frame.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 12), columnspan=3)

    tk.Label(option_frame, text="Choose Career Goal:",
             font=("Segoe UI", 13, "bold"), anchor="w", bg="#fafdff", fg="#295090").pack(anchor="w")
    combo_goal = ttk.Combobox(option_frame,
        values=["Full Stack Developer", "AI/ML Engineer", "Data Scientist"],
        font=("Segoe UI", 12),
        state="readonly", width=32
    )
    combo_goal.pack(pady=(7, 2))
    combo_goal.current(0)

    tk.Label(option_frame, text="Your Skills (comma-separated):",
             font=("Segoe UI", 13, "bold"), bg="#fafdff", fg="#295090").pack(anchor="w", pady=(12,2))
    skill_entry = tk.Entry(option_frame,
                           width=36, font=("Segoe UI", 12), relief="groove",
                           borderwidth=1, bg="#f1f7fc")
    skill_entry.pack()

    # --- Beautiful Quiz Section ---
    quiz_card = tk.Frame(card, bg="#e8f2fd", bd=0, highlightthickness=1, highlightbackground="#79a4df")
    quiz_card.grid(row=1, column=0, padx=18, pady=(8, 16), sticky="ew", columnspan=3)

    quiz_header = tk.Label(quiz_card, text="Quiz",
                           font=("Segoe UI", 14, "bold"),
                           bg="#b6d3fa", fg="#184789", pady=7)
    quiz_header.grid(row=0, column=0, columnspan=2, sticky="ew")

    quiz_bank = {
        "AI/ML Engineer": [
            ("What is supervised learning?", "Learning with labeled data"),
            ("What is precision?", "TP / (TP + FP)"),
            ("What is backpropagation?", "Gradient-based optimization"),
        ],
        "Full Stack Developer": [
            ("What is HTML used for?", "Structure"),
            ("Which is a JavaScript framework?", "React"),
            ("What is server-side rendering?", "Rendering on server"),
        ],
        "Data Scientist": [
            ("What is a DataFrame?", "Pandas object"),
            ("Which plot is used for distributions?", "Histogram"),
            ("What is PCA?", "Dimensionality reduction"),
        ]
    }

    quiz_labels, quiz_entries = [], []
    def render_questions():
        for lab in quiz_labels:
            lab.destroy()
        for ent in quiz_entries:
            ent.destroy()
        quiz_labels.clear()
        quiz_entries.clear()
        goal = combo_goal.get()
        qs = quiz_bank.get(goal, [])
        for i, (question, _) in enumerate(qs):
            lab = tk.Label(quiz_card, text=f"{i + 1}. {question}",
                           font=("Segoe UI", 11), anchor="w", bg="#e8f2fd", fg="#1e2733",
                           wraplength=325, justify="left")
            ent = tk.Entry(quiz_card, width=28, font=("Segoe UI", 11), relief="groove", borderwidth=1, bg="#f7faff")
            lab.grid(row=1 + i, column=0, sticky="w", padx=20, pady=(10 if i==0 else 4, 2))
            ent.grid(row=1 + i, column=1, padx=7, pady=(10 if i==0 else 4, 2))
            quiz_labels.append(lab)
            quiz_entries.append(ent)

    combo_goal.bind("<<ComboboxSelected>>", lambda e: render_questions())
    render_questions()  # Initial quiz

    # --- Output Box (with fancier style) ---
    output_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, height=20,
                                           font=("Consolas", 11), padx=12, pady=10,
                                           bg="#fafdff", borderwidth=2, relief='groove')
    output_box.pack(fill="both", expand=True, padx=40, pady=(5, 22))
    output_box.config(state="disabled")

    def on_submit():
        global model
        output_box.config(state="normal")
        output_box.delete(1.0, tk.END)
        if model is None:
            output_box.insert(tk.END, "Error: Gemini API model is not initialized. Please restart the application and provide a valid API key.\n")
            output_box.config(state="disabled")
            return
        career_goal = combo_goal.get()
        skills = skill_entry.get()
        user_answers = [ent.get() for ent in quiz_entries]
        qs_with_answers = quiz_bank.get(career_goal, [])
        quiz_section_content = "\n--- Quiz Results ---\n"
        score = 0
        if not qs_with_answers:
            quiz_section_content += "No quiz questions available for the selected career goal.\n\n"
        else:
            for i, (question, correct_answer) in enumerate(qs_with_answers):
                user_ans = user_answers[i].strip() if i < len(user_answers) else ""
                is_correct = "Incorrect"
                feedback_emoji = "❌"
                if user_ans.lower() == correct_answer.lower():
                    is_correct = "Correct"
                    feedback_emoji = "✅"
                    score += 1
                quiz_section_content += f"{i+1}. Question: {question}\n"
                quiz_section_content += f"   Your Answer: {user_ans}\n"
                quiz_section_content += f"   Correct Answer: {correct_answer}\n"
                quiz_section_content += f"   Result: {is_correct} {feedback_emoji}\n\n"
            quiz_section_content += f"You scored {score} out of {len(qs_with_answers)} on the quiz.\n"
        quiz_section_content += "--------------------\n\n"
        output_box.insert(tk.END, quiz_section_content)
        output_box.see(tk.END)
        output_box.insert(tk.END, "Generating career pathway...\n")
        root.update_idletasks()
        rest = generate_career_pathway(model, career_goal, skills)
        output_box.insert(tk.END, rest)
        output_box.see(tk.END)
        output_box.config(state="disabled")

    # Modern Blue Button
    button_style = {
        "font": ("Segoe UI", 13, "bold"),
        "bg": "#206bcc",
        "fg": "#fff",
        "activebackground": "#114183",
        "activeforeground": "#eaf6fb",
        "relief": "flat",
        "bd": 0,
        "padx": 22,
        "pady": 9,
        "cursor": "hand2"
    }
    submit_btn = tk.Button(card, text="Generate Pathway", command=on_submit, **button_style)
    submit_btn.grid(row=99, column=0, columnspan=2, pady=18, sticky="ew", padx=46)

    root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    setup_api_popup()
    root.destroy()
    main_tkinter_ui()
