# OOP Notes: Training Management System

**Name:** Name Surname
**Project file:** `Name_Surname_OOP_Project.py`

## 1. Project Overview

This application manages a training center. It stores **instructors**, **trainees**, and **tracks** (courses) in a `System` class. It validates all input, calculates workload and salary, and saves and loads data to a JSON file.

| Class | Role |
|---|---|
| `Person` (abstract) | Base class holding what every person has: name, email, id |
| `Instructor(Person)` | A person who teaches one or more tracks |
| `Trainee(Person)` | A person enrolled in one track, with a progress percentage |
| `Track` | A course with a name, duration (hours) and hourly rate |
| `System` | The manager class: add, find, search, update, delete, save and load |

---

## 2. Where Each OOP Principle Is Applied

### 2.1 Encapsulation

**Idea:** Keep an object's data private and control access to it through methods.

**Where it is applied:**

- **Private attributes** use a double underscore: `__name`, `__email`, `__Pid` in `Person`; `__duration`, `__hourly_rate` in `Track`; `__progress` in `Trainee`; and `__instructors`, `__trainees`, `__tracks` in `System`.
- **Properties with setters** control reading and writing. For example, `Person.name` is a property, and its setter calls `validate_text()` before storing the value. The constructor assigns `self.name = name` (not `self.__name`), so the setter and its validation always run.
- **Validation inside the setters** protects the object from invalid state:
  - Names must be text of at least 2 characters.
  - Email must contain `@` and a `.` after the `@`.
  - `duration` and `hourly_rate` must be positive numbers.
  - `progress` must be between 0 and 100.
- **Read-only data:** `id` has a getter but no setter, so it cannot change after creation.
- **Defensive copies:** `Instructor.tracks` and the `System` properties (`instructors`, `trainees`, `tracks`) return `list(...)`, a copy. Outside code cannot modify the internal lists directly; it has to use methods like `add_trainee()`.

### 2.2 Abstraction

**Idea:** Hide the implementation details and expose only what is essential. Define a contract that subclasses must follow.

**Where it is applied:**

- `Person` inherits from `ABC` and declares two `@abstractmethod`s: `get_summary()` and `calc_workload()`.
- `Person` cannot be instantiated directly. Every subclass must implement both methods, otherwise Python raises a `TypeError`.
- `Person` only says *what* a person must be able to do. Each subclass decides *how*.
- The `System` class also abstracts the details. A user calls `save_to_file()` or `add_trainee()` without knowing how JSON is built or how duplicates are checked.
- The helper functions `validate_text()` and `validate_positive_number()` hide the validation logic. This keeps the classes clean and avoids repeating code.

### 2.3 Inheritance

**Idea:** A child class reuses and extends the code of a parent class.

**Where it is applied:**

- `Instructor(Person)` and `Trainee(Person)` both inherit from `Person`.
- Both call `super().__init__(name, email, id)`, so name, email and id are validated and stored in one place. The code is not duplicated.
- Each child adds only what is specific to it:
  - `Instructor` adds `specialization`, `tracks` and `calc_salary()`.
  - `Trainee` adds `track` and `progress`.

### 2.4 Polymorphism

**Idea:** The same method name behaves differently depending on the object's class.

**Where it is applied:**

- `calc_workload()` has the same name in both subclasses but a different behavior:
  - `Instructor.calc_workload()` returns the **total hours of all tracks taught**.
  - `Trainee.calc_workload()` returns the **hours completed**, which is `duration × progress / 100`.
- `get_summary()` is overridden in the same way. The instructor returns a teaching summary, and the trainee returns an enrollment and progress summary.
- The `System` class treats both as `Person`. Methods like `find_by_id()` and `search_by_name()` work on a combined list of instructors and trainees, and the right behavior is used for each object.
- Example:
  ```python
  for person in system.instructors + system.trainees:
      print(person.get_summary())   # different output for each class
  ```

### 2.5 Composition (Has-A Relationship)

**Idea:** An object is built from other objects.

**Where it is applied:**

- An `Instructor` **has** a list of `Track` objects. The `tracks` setter checks that each item is a `Track`.
- A `Trainee` **has** one `Track` object.
- `System` **has** lists of `Instructor`, `Trainee` and `Track` objects.
- `Instructor.calc_salary()` uses the composed `Track` objects: `track.duration * track.hourly_rate`.
- `System.delete_track()` protects this relationship. It refuses to delete a track while an instructor teaches it or a trainee is enrolled in it.

---

## 3. Other Design Points

- **Data validation:** All input is checked before an object is created or changed. `update_trainee()` and `update_instructor()` build a *new* object first, so all validation happens before the old object is replaced. If validation fails, the existing data stays unchanged.
- **Uniqueness rules:** `System` rejects duplicate IDs across all people, and duplicate track names (case-insensitive).
- **Serialization (JSON):** Each class has a `to_dict()` method that converts its object to a dictionary. `save_to_file()` writes everything with `json.dump`. `load_from_file()` reads the file back and **rebuilds the objects**, using a `track_map` dictionary so each instructor and trainee points to the correct `Track` object.
- **Error handling:** Invalid input raises `ValueError` with a clear message. `load_from_file()` handles a missing file with `FileNotFoundError`.

---

## 4. Summary Table

| OOP Principle | Main Location | Example |
|---|---|---|
| Encapsulation | All classes | Private `__attributes`, `@property` and setters with validation |
| Abstraction | `Person`, `System` | `ABC` and `@abstractmethod` on `get_summary()` and `calc_workload()` |
| Inheritance | `Instructor`, `Trainee` | `class Instructor(Person)` with `super().__init__()` |
| Polymorphism | `Instructor`, `Trainee` | Different `calc_workload()` and `get_summary()` in each class |
| Composition | `Instructor`, `Trainee`, `System` | An instructor has `Track` objects; `System` has all objects |
