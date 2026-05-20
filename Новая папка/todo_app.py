from tkinter import Tk, Label, Button, Entry, Listbox, END, messagebox
from datetime import date, datetime


TASKS_FILE = "tasks.txt"

class Task:

    def __init__(self, title: str, deadline: date):
        self.title = title
        self.deadline = deadline

    def days_left(self) -> int:
        return (self.deadline - date.today()).days

    def status(self) -> str:
        days = self.days_left()

        if days < 0:
            return "expired"
        elif days == 0:
            return "current"
        else:
            return "future"

    def to_file_format(self) -> str:
        return f"{self.title}|{self.deadline.isoformat()}"

    @staticmethod
    def from_file_format(line: str):
        title, deadline_str = line.strip().split("|")
        deadline = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        return Task(title, deadline)

class TaskRepository:
    
    def __init__(self, filename: str):
        self.filename = filename

    def load_tasks(self) -> list[Task]:
        tasks = []

        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                for line in file:
                    line = line.strip()

                    if line:
                        try:
                            tasks.append(Task.from_file_format(line))
                        except ValueError:
                            pass

        except FileNotFoundError:
            open(self.filename, "w", encoding="utf-8").close()

        return tasks

    def save_tasks(self, tasks: list[Task]):
        with open(self.filename, "w", encoding="utf-8") as file:
            for task in tasks:
                file.write(task.to_file_format() + "\n")


class TaskService:

    def __init__(self, repository: TaskRepository):
        self.repository = repository
        self.tasks = self.repository.load_tasks()

    def add_task(self, title: str, deadline: date):
        task = Task(title, deadline)
        self.tasks.append(task)
        self.repository.save_tasks(self.tasks)

    def delete_task(self, index: int):
        if 0 <= index < len(self.tasks):
            del self.tasks[index]
            self.repository.save_tasks(self.tasks)

    def get_tasks(self) -> list[Task]:
        return self.tasks


class TodoApp:

    def __init__(self, root: Tk, service: TaskService):
        self.root = root
        self.service = service
        self.root.title("что мне делать, как мне жить?")
        self.root.geometry("600x500")
        self.root.configure(bg="black")
        self.create_widgets()
        self.load_tasks_to_listbox()

    def create_widgets(self):
        self.title_label = Label(
            self.root,
            text="мои текущие задачи",
            font=("Georgia", 28, "bold underline"),
            fg="yellow",
            bg="black"
        )
        self.title_label.pack(pady=20)
        self.task_entry = Entry(
            self.root,
            font=("Arial", 14),
            width=40
        )
        self.task_entry.pack(pady=5)
        self.task_entry.insert(0, "введите задачу")

        self.date_entry = Entry(
            self.root,
            font=("Arial", 14),
            width=40
        )
        self.date_entry.pack(pady=5)
        self.date_entry.insert(0, "дата: ГГГГ-ММ-ДД")

        self.add_button = Button(
            self.root,
            text="добавить задачу",
            font=("Arial", 12),
            command=self.add_task
        )
        self.add_button.pack(pady=5)

        self.delete_button = Button(
            self.root,
            text="удалить выбранную задачу",
            font=("Arial", 12),
            command=self.delete_task
        )
        self.delete_button.pack(pady=5)

        self.tasks_listbox = Listbox(
            self.root,
            font=("Arial", 14),
            width=55,
            height=12,
            bg="black",
            selectbackground="gray"
        )
        self.tasks_listbox.pack(pady=15)

    def load_tasks_to_listbox(self):
        self.tasks_listbox.delete(0, END)

        tasks = self.service.get_tasks()

        for task in tasks:
            days = task.days_left()

            if days < 0:
                text = f"прошло {-days} дней от {task.title}"
                color = "red"
            elif days == 0:
                text = f"прямо щас происходит {task.title}"
                color = "orange"
            else:
                text = f"осталось {days} дней до {task.title}"
                color = "white"

            self.tasks_listbox.insert(END, text)
            index = self.tasks_listbox.size() - 1
            self.tasks_listbox.itemconfig(index, fg=color)

    def add_task(self):
        title = self.task_entry.get().strip()
        deadline_str = self.date_entry.get().strip()

        if not title or title == "введите задачу":
            messagebox.showerror("ошибка", "введите название задачи")
            return

        try:
            deadline = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("ошибка", "дата должна быть в формате ГГГГ-ММ-ДД")
            return

        self.service.add_task(title, deadline)

        self.task_entry.delete(0, END)
        self.date_entry.delete(0, END)

        self.load_tasks_to_listbox()

    def delete_task(self):
        selected = self.tasks_listbox.curselection()

        if not selected:
            messagebox.showerror("ошибка", "выберите задачу для удаления")
            return

        index = selected[0]
        self.service.delete_task(index)

        self.load_tasks_to_listbox()

def main():
    repository = TaskRepository(TASKS_FILE)
    service = TaskService(repository)

    root = Tk()
    app = TodoApp(root, service)
    root.mainloop()

if __name__ == "__main__":
    main()