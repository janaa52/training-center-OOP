from abc import ABC,abstractmethod
import json

def validate_text(value, field_name):
   if not isinstance(value, str):
      raise ValueError(f"{field_name} must be text")
   value = value.strip()
   if len(value) < 2:
      raise ValueError(f"{field_name} must be 2 or more characters")
   return value

def validate_positive_number(value, field_name):
   if not isinstance(value, (int,float)) or value <= 0:
      raise ValueError(f"{field_name} must be a positive number")
   return value


class Person(ABC):
   def __init__(self, name, email, id):
      self.name = name # ba call el setter function, law aamlt .__name it would skip the setter
      self.email = email
      if not isinstance(id, int):
         raise ValueError("id must be a whole number")
      self.__Pid = validate_positive_number(id, "id")

   @property
   def name(self):
      return self.__name 
   
   @name.setter
   def name(self, name):
      self.__name = validate_text(name, "name") 

   @property
   def email(self):
      return self.__email
   @email.setter
   def email(self, email):
      if not isinstance(email,str) or ("@" not in email or "." not in email.split("@")[-1]):
         raise ValueError("email is invalid")
      self.__email = email

   @property
   def id(self):
      return self.__Pid
   
   @abstractmethod
   def get_summary(self) -> str: # return info
      ...

   @abstractmethod
   def calc_workload(self) -> float: # returns (total hours of workk momkn)
      ...

class Track:
   def __init__(self, name, duration, hourly_rate):
      self.name = name
      self.duration = duration
      self.hourly_rate = hourly_rate

   @property
   def name(self):         
      return self.__name   
   @name.setter
   def name(self, name):
      self.__name = validate_text(name, "track name")      

   @property
   def duration(self):
       return self.__duration
   
   @duration.setter
   def duration(self, duration):
      self.__duration = validate_positive_number(duration, "track duration")

   @property
   def hourly_rate(self):
      return self.__hourly_rate
   
   @hourly_rate.setter
   def hourly_rate(self, hourly_rate):
      self.__hourly_rate = validate_positive_number(hourly_rate, "track hourly rate")

   def to_dict(self): # for json, aashan converting objects to dictionaries 
      return {
         "name": self.name,
         "duration": self.duration, 
         "hourly_rate": self.hourly_rate     
      }

class Instructor(Person):
   def __init__(self,name, email, id, specialization, tracks):
      super().__init__(name, email, id)
      self.specialization = specialization
      self.tracks = tracks

   @property
   def specialization(self):
      return self.__specialization
   
   @specialization.setter
   def specialization(self, specialization):
      self.__specialization = validate_text(specialization, "specialization")

   @property
   def tracks(self):
      return list(self.__tracks) 
   
   @tracks.setter
   def tracks(self, tracks):
      if not isinstance(tracks, list) or len(tracks) == 0:
         raise ValueError("tracks must be a non-empty list")
      for track in tracks:
         if not isinstance(track, Track): #composition: instructor has tracks, track is a class
            raise ValueError("each track must be an object in Track class")
      self.__tracks = list(tracks)

   def calc_workload(self) -> float:
      return sum(track.duration for track in self.tracks) # total hours of all tracks
   
   def get_summary(self) -> str:
      return f"Instructor {self.name} specializes in {self.specialization} and teaches {len(self.tracks)} tracks."
   
   def calc_salary(self) -> float:
      return sum(track.duration * track.hourly_rate for track in self.tracks) # total salary hourly rate*duration 

   def to_dict(self):
      return {
         "name": self.name,
         "email": self.email,
         "id": self.id,
         "specialization": self.specialization,
         "tracks": [track.name for track in self.tracks] # convert each track in list to dictionary
      }

class Trainee(Person):
   def __init__(self, name, email, id, track, progress):
      super().__init__(name, email, id)
      self.track = track
      self.progress = progress

   @property
   def track(self):
      return self.__track
   
   @track.setter
   def track(self, track):
      if not isinstance(track, Track):
         raise ValueError("track must be an object in Track class")
      self.__track = track

   @property
   def progress(self):
      return self.__progress
   
   @progress.setter
   def progress(self, progress):
      if not isinstance(progress, (int,float)) or not (0 <= progress <= 100):
         raise ValueError("progress must be a number between 0 and 100")
      self.__progress = progress

   def calc_workload(self) -> float:
      return self.track.duration * (self.progress / 100) #total hours based on progress
   
   def get_summary(self) -> str:
      return f"Trainee {self.name} is enrolled in {self.track.name} with {self.calc_workload():.2f} completed hours and {self.progress}% progress."

   def to_dict(self):
      return {
         "name": self.name,
         "email": self.email,
         "id": self.id,
         "track": self.track.name,
         "progress": self.progress
      }

class System:
   def __init__(self):
      self.__instructors = []
      self.__trainees = []
      self.__tracks = []

   @property
   def instructors(self): # aashan a return a copy fa cant be edited mn bara
      return list(self.__instructors) # shallow copy 

   @property
   def trainees(self):
      return list(self.__trainees)

   @property
   def tracks(self):
      return list(self.__tracks)

   def add_instructor(self, instructor):
      if not isinstance(instructor, Instructor):
         raise ValueError("instructor must be an object in Instructor class")
      if any(person.id == instructor.id for person in self.__instructors + self.__trainees):
         raise ValueError("person with this ID already exists in the system")
      self.__instructors.append(instructor)

   def add_trainee(self, trainee):
      if not isinstance(trainee, Trainee):
         raise ValueError("trainee must be an object in Trainee class")
      if any(person.id == trainee.id for person in self.__instructors + self.__trainees):
         raise ValueError("person with this ID already exists in the system")
      self.__trainees.append(trainee)

   def add_track(self, track):
      if not isinstance(track, Track):
         raise ValueError("track must be an object in Track class")
      if any(existing_track.name.lower() == track.name.lower() for existing_track in self.__tracks):
         raise ValueError("track with this name already exists in the system")
      self.__tracks.append(track)

   def delete_track(self, track_name):
        if not isinstance(track_name, str):
            raise ValueError("track name must be text")
        track_name = track_name.strip().lower()
        for track in self.__tracks:
            if track.name.lower() == track_name:
                if any(track in instructor.tracks for instructor in self.__instructors):
                    raise ValueError("track is currently assigned to an instructor")
                if any(trainee.track == track for trainee in self.__trainees):
                    raise ValueError("a trainee is currently enrolled in this track")
                self.__tracks.remove(track)
                return
        raise ValueError("No track found with the given name")
         
   def find_by_id(self, id):
      for person in self.__instructors + self.__trainees:
         if person.id == id:
            return person
      raise ValueError("No person found with the given ID")

   def search_by_name(self, name):
         name = name.strip().lower()
         return [person for person in self.__instructors + self.__trainees if name in person.name.lower()]

   def delete_by_id(self, id):
      person = self.find_by_id(id)
      if isinstance(person, Instructor):
         self.__instructors.remove(person)
      elif isinstance(person, Trainee):
         self.__trainees.remove(person)

   def update_trainee(self, person_id, name, email, track, progress):
        old = self.find_by_id(person_id)
        if not isinstance(old, Trainee):
            raise ValueError("this id does not belong to a trainee")
        new = Trainee(name, email, person_id, track, progress) #validates everything first
        self.__trainees[self.__trainees.index(old)] = new

   def update_instructor(self, person_id, name, email, specialization, tracks):
         old = self.find_by_id(person_id)
         if not isinstance(old, Instructor):
            raise ValueError("this id does not belong to an instructor")
         new = Instructor(name, email, person_id, specialization, tracks)
         self.__instructors[self.__instructors.index(old)] = new

   #json 
   def save_to_file(self, filename="training_data.json"):
        data = {
            "tracks": [track.to_dict() for track in self.__tracks],
            "instructors": [inst.to_dict() for inst in self.__instructors],
            "trainees": [tr.to_dict() for tr in self.__trainees],
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4) # converts python objects into json and writes it into f

   def load_from_file(self, filename="training_data.json"):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return None

        self.__tracks.clear()
        self.__instructors.clear()
        self.__trainees.clear() ######

        track_map = {} #create empty dict for easy lookup of tracks by name
        for item in data.get("tracks", []):
            track = Track(item["name"], item["duration"], item["hourly_rate"])
            self.__tracks.append(track)
            track_map[track.name] = track

        for item in data.get("instructors", []):
            assigned_tracks = [track_map[name] for name in item["tracks"] if name in track_map]
            inst = Instructor(item["name"], item["email"], item["id"], item["specialization"], assigned_tracks)
            self.__instructors.append(inst)

        for item in data.get("trainees", []):
            track = track_map[item["track"]]
            tr = Trainee(item["name"], item["email"], item["id"], track, item["progress"])
            self.__trainees.append(tr)
