import tkinter as tk
from tkinter import ttk, messagebox
from main import System, Track, Trainee, Instructor

system = System()

root = tk.Tk()
root.title("Training Center")
root.geometry("950x600")

try:
    system.load_from_file() # load saved data lw file mawgod
except Exception as error:
    messagebox.showerror("Load error", f"Could not load saved data:\n{error}")


def add_field(parent, label, row):
    """Puts a label and an entry box on one row of a form. Returns the entry."""
    ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=5, pady=2)
    entry = ttk.Entry(parent, width=25)
    entry.grid(row=row, column=1, padx=5, pady=2)
    return entry


def make_table(parent, columns):
    """Creates a table (Treeview) with the given column names."""
    table = ttk.Treeview(parent, columns=columns, show="headings", height=10)
    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=110)
    table.pack(fill="both", expand=True, padx=5, pady=5)
    return table


def set_text(entry, value):
    entry.delete(0, "end")
    entry.insert(0, str(value))


def clear(*entries):
    for entry in entries:
        entry.delete(0, "end")


def to_int(text, field):
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"{field} must be a whole number")


def to_float(text, field):
    try:
        return float(text)
    except ValueError:
        raise ValueError(f"{field} must be a number")


def selected_key(table):
    """Returns the key of the selected row (we use the id or name as the key)."""
    selected = table.selection()
    if not selected:
        raise ValueError("Please select a row first")
    return selected[0]


def find_track(name):
    """Turns a track name typed by the user into the real Track object."""
    for track in system.tracks:
        if track.name.lower() == name.strip().lower():
            return track
    raise ValueError(f"Track '{name.strip()}' not found. Add it in the Tracks tab first.")


def parse_tracks(text):
    """'ML, Web' -> [Track ML, Track Web]"""
    result = []
    for name in text.split(","):
        if name.strip():
            track = find_track(name)
            if track not in result:
                result.append(track)
    return result


def show_error(error):
    messagebox.showerror("Error", str(error))


def refresh_tracks():
    tracks_table.delete(*tracks_table.get_children())
    for t in system.tracks:
        tracks_table.insert("", "end", iid=t.name, values=(t.name, t.duration, t.hourly_rate))
    trainee_track_box["values"] = [t.name for t in system.tracks]


def refresh_trainees(people=None):
    if people is None:
        people = system.trainees
    trainees_table.delete(*trainees_table.get_children())
    for p in people:
        trainees_table.insert("", "end", iid=str(p.id), values=(
            p.id, p.name, p.email, p.track.name, p.progress, round(p.calc_workload(), 1)))


def refresh_instructors(people=None):
    if people is None:
        people = system.instructors
    instructors_table.delete(*instructors_table.get_children())
    for p in people:
        instructors_table.insert("", "end", iid=str(p.id), values=(
            p.id, p.name, p.email, p.specialization,
            ", ".join(t.name for t in p.tracks), p.calc_workload(), p.calc_salary()))


def save_and_refresh():
    system.save_to_file()
    refresh_tracks()
    refresh_trainees()
    refresh_instructors()


def add_track():
    try:
        track = Track(track_name.get(),
                      to_float(track_hours.get(), "Duration"),
                      to_float(track_rate.get(), "Hourly rate"))
        system.add_track(track)
        save_and_refresh()
        clear(track_name, track_hours, track_rate)
    except ValueError as error:
        show_error(error)


def delete_track():
    try:
        system.delete_track(selected_key(tracks_table))
        save_and_refresh()
    except ValueError as error:
        show_error(error)

def add_trainee():
    try:
        trainee = Trainee(trainee_name.get(), trainee_email.get(),
                          to_int(trainee_id.get(), "ID"),
                          find_track(trainee_track_box.get()),
                          to_float(trainee_progress.get(), "Progress"))
        system.add_trainee(trainee)
        save_and_refresh()
        clear(trainee_id, trainee_name, trainee_email, trainee_progress)
        trainee_track_box.set("")
    except ValueError as error:
        show_error(error)


def edit_trainee():
    try:
        person_id = to_int(selected_key(trainees_table), "ID")
        system.update_trainee(person_id, trainee_name.get(), trainee_email.get(),
                              find_track(trainee_track_box.get()),
                              to_float(trainee_progress.get(), "Progress"))
        save_and_refresh()
    except ValueError as error:
        show_error(error)


def delete_trainee():
    try:
        person_id = to_int(selected_key(trainees_table), "ID")
        if messagebox.askyesno("Confirm", "Delete this trainee?"):
            system.delete_by_id(person_id)
            save_and_refresh()
    except ValueError as error:
        show_error(error)


def search_trainees():
    found = [p for p in system.search_by_name(trainee_search.get()) if isinstance(p, Trainee)]
    refresh_trainees(found)


def fill_trainee_form(event):
    """When a row is clicked, copy its data into the form so it can be edited."""
    if not trainees_table.selection():
        return
    person = system.find_by_id(int(trainees_table.selection()[0]))
    set_text(trainee_id, person.id)
    set_text(trainee_name, person.name)
    set_text(trainee_email, person.email)
    set_text(trainee_progress, person.progress)
    trainee_track_box.set(person.track.name)


def add_instructor():
    try:
        instructor = Instructor(instructor_name.get(), instructor_email.get(),
                                to_int(instructor_id.get(), "ID"),
                                instructor_specialization.get(),
                                parse_tracks(instructor_tracks.get()))
        system.add_instructor(instructor)
        save_and_refresh()
        clear(instructor_id, instructor_name, instructor_email,
              instructor_specialization, instructor_tracks)
    except ValueError as error:
        show_error(error)


def edit_instructor():
    try:
        person_id = to_int(selected_key(instructors_table), "ID")
        system.update_instructor(person_id, instructor_name.get(), instructor_email.get(),
                                 instructor_specialization.get(),
                                 parse_tracks(instructor_tracks.get()))
        save_and_refresh()
    except ValueError as error:
        show_error(error)


def delete_instructor():
    try:
        person_id = to_int(selected_key(instructors_table), "ID")
        if messagebox.askyesno("Confirm", "Delete this instructor?"):
            system.delete_by_id(person_id)
            save_and_refresh()
    except ValueError as error:
        show_error(error)


def search_instructors():
    found = [p for p in system.search_by_name(instructor_search.get()) if isinstance(p, Instructor)]
    refresh_instructors(found)


def fill_instructor_form(event):
    if not instructors_table.selection():
        return
    person = system.find_by_id(int(instructors_table.selection()[0]))
    set_text(instructor_id, person.id)
    set_text(instructor_name, person.name)
    set_text(instructor_email, person.email)
    set_text(instructor_specialization, person.specialization)
    set_text(instructor_tracks, ", ".join(t.name for t in person.tracks))


tabs = ttk.Notebook(root)
tabs.pack(fill="both", expand=True, padx=10, pady=10)

# ---- Tracks tab ----
tracks_tab = ttk.Frame(tabs)
tabs.add(tracks_tab, text="Tracks")

track_form = ttk.Frame(tracks_tab)
track_form.pack(anchor="w", pady=5)
track_name = add_field(track_form, "Track name", 0)
track_hours = add_field(track_form, "Duration (hours)", 1)
track_rate = add_field(track_form, "Hourly rate", 2)

track_buttons = ttk.Frame(tracks_tab)
track_buttons.pack(anchor="w")
ttk.Button(track_buttons, text="Add track", command=add_track).pack(side="left", padx=5)
ttk.Button(track_buttons, text="Delete selected", command=delete_track).pack(side="left", padx=5)

tracks_table = make_table(tracks_tab, ("Name", "Hours", "Rate"))


trainees_tab = ttk.Frame(tabs)
tabs.add(trainees_tab, text="Trainees")

trainee_form = ttk.Frame(trainees_tab)
trainee_form.pack(anchor="w", pady=5)
trainee_id = add_field(trainee_form, "ID", 0)
trainee_name = add_field(trainee_form, "Name", 1)
trainee_email = add_field(trainee_form, "Email", 2)
ttk.Label(trainee_form, text="Track").grid(row=3, column=0, sticky="w", padx=5, pady=2)
trainee_track_box = ttk.Combobox(trainee_form, width=22, state="readonly")
trainee_track_box.grid(row=3, column=1, padx=5, pady=2)
trainee_progress = add_field(trainee_form, "Progress (0-100)", 4)

trainee_buttons = ttk.Frame(trainees_tab)
trainee_buttons.pack(anchor="w")
ttk.Button(trainee_buttons, text="Add", command=add_trainee).pack(side="left", padx=5)
ttk.Button(trainee_buttons, text="Save changes", command=edit_trainee).pack(side="left", padx=5)
ttk.Button(trainee_buttons, text="Delete selected", command=delete_trainee).pack(side="left", padx=5)

trainee_search_row = ttk.Frame(trainees_tab)
trainee_search_row.pack(anchor="w", pady=5)
ttk.Label(trainee_search_row, text="Search by name:").pack(side="left", padx=5)
trainee_search = ttk.Entry(trainee_search_row, width=20)
trainee_search.pack(side="left")
ttk.Button(trainee_search_row, text="Search", command=search_trainees).pack(side="left", padx=5)
ttk.Button(trainee_search_row, text="Show all", command=refresh_trainees).pack(side="left")

trainees_table = make_table(trainees_tab, ("ID", "Name", "Email", "Track", "Progress %", "Hours done"))
trainees_table.bind("<<TreeviewSelect>>", fill_trainee_form)


instructors_tab = ttk.Frame(tabs)
tabs.add(instructors_tab, text="Instructors")

instructor_form = ttk.Frame(instructors_tab)
instructor_form.pack(anchor="w", pady=5)
instructor_id = add_field(instructor_form, "ID", 0)
instructor_name = add_field(instructor_form, "Name", 1)
instructor_email = add_field(instructor_form, "Email", 2)
instructor_specialization = add_field(instructor_form, "Specialization", 3)
instructor_tracks = add_field(instructor_form, "Tracks (comma separated)", 4)

instructor_buttons = ttk.Frame(instructors_tab)
instructor_buttons.pack(anchor="w")
ttk.Button(instructor_buttons, text="Add", command=add_instructor).pack(side="left", padx=5)
ttk.Button(instructor_buttons, text="Save changes", command=edit_instructor).pack(side="left", padx=5)
ttk.Button(instructor_buttons, text="Delete selected", command=delete_instructor).pack(side="left", padx=5)

instructor_search_row = ttk.Frame(instructors_tab)
instructor_search_row.pack(anchor="w", pady=5)
ttk.Label(instructor_search_row, text="Search by name:").pack(side="left", padx=5)
instructor_search = ttk.Entry(instructor_search_row, width=20)
instructor_search.pack(side="left")
ttk.Button(instructor_search_row, text="Search", command=search_instructors).pack(side="left", padx=5)
ttk.Button(instructor_search_row, text="Show all", command=refresh_instructors).pack(side="left")

instructors_table = make_table(
    instructors_tab, ("ID", "Name", "Email", "Specialization", "Tracks", "Hours", "Salary"))
instructors_table.bind("<<TreeviewSelect>>", fill_instructor_form)




refresh_tracks()
refresh_trainees()
refresh_instructors()
root.mainloop()