import tkinter as tk
from tkinter import filedialog, messagebox
import PyPDF2

# ---------------- PDF MCQ READER ---------------- #
def load_questions_from_pdf(pdf_path):
    questions = []
    with open(pdf_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text()

    blocks = text.split("Q")
    for block in blocks[1:]:
        lines = block.strip().split("\n")
        question = lines[0][3:]
        options = lines[1:5]
        answer = lines[5].split(":")[1].strip()
        questions.append({
            "question": question,
            "options": options,
            "answer": answer,
            "user": None,
            "status": "unanswered"
        })
    return questions

# ---------------- GUI APP ---------------- #
class MCQApp:
    def __init__(self, root, questions):
        self.root = root
        self.questions = questions
        self.qno = 0
        self.score = 0

        root.title("PDF MCQ Exam System")
        root.geometry("1000x600")

        # Question Area
        self.q_label = tk.Label(root, text="", wraplength=600, font=("Arial", 14))
        self.q_label.pack(pady=20)

        self.var = tk.StringVar()
        self.options = []
        for i in range(4):
            rb = tk.Radiobutton(root, text="", variable=self.var, value=chr(65+i),
                                font=("Arial", 12))
            rb.pack(anchor="w", padx=50)
            self.options.append(rb)

        # Buttons
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Submit", command=self.submit).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="Skip", command=self.skip).grid(row=0, column=1, padx=10)
        tk.Button(btn_frame, text="Quit", command=self.quit_exam).grid(row=0, column=2, padx=10)

        # Sidebar
        self.sidebar = tk.Frame(root, width=200)
        self.sidebar.pack(side="right", fill="y")

        self.nav_buttons = []
        for i in range(len(questions)):
            b = tk.Button(self.sidebar, text=str(i+1), width=4,
                          command=lambda i=i: self.goto(i))
            b.pack(pady=2)
            self.nav_buttons.append(b)

        self.load_question()

    def load_question(self):
        q = self.questions[self.qno]
        self.q_label.config(text=f"Q{self.qno+1}. {q['question']}")
        self.var.set(q["user"])
        for i, opt in enumerate(q["options"]):
            self.options[i].config(text=opt)

    def submit(self):
        q = self.questions[self.qno]
        if not self.var.get():
            messagebox.showwarning("Warning", "Select an option")
            return
        q["user"] = self.var.get()
        if q["user"] == q["answer"]:
            q["status"] = "correct"
            self.nav_buttons[self.qno].config(bg="green")
            self.score += 1
        else:
            q["status"] = "wrong"
            self.nav_buttons[self.qno].config(bg="red")
        self.next()

    def skip(self):
        self.questions[self.qno]["status"] = "skipped"
        self.nav_buttons[self.qno].config(bg="blue")
        self.next()

    def next(self):
        if self.qno < len(self.questions) - 1:
            self.qno += 1
            self.load_question()

    def goto(self, i):
        self.qno = i
        self.load_question()

    def quit_exam(self):
        messagebox.showinfo("Result",
                            f"Score: {self.score}/{len(self.questions)}")
        self.root.destroy()

# ---------------- MAIN ---------------- #
def main():
    root = tk.Tk()
    pdf_path = filedialog.askopenfilename(
        title="Select MCQ PDF",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not pdf_path:
        return
    questions = load_questions_from_pdf(pdf_path)
    MCQApp(root, questions)
    root.mainloop()

main()
