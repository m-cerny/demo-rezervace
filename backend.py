from nicegui import ui, app
from passlib.hash import sha512_crypt
from random import randint
from os import path
from datetime import datetime, timedelta
import json

script_dir = path.dirname(path.abspath(__file__))
db_path = path.join(script_dir, "db.json")
admin_users_path = path.join(script_dir, "admin_users.json")

# Authentication class
class Authentication:

    def __init__(self):
        pass

    @staticmethod
    def gen_id():
        with open(db_path, "r+") as f:
            db = json.load(f)
            users_id = db["last_id"]+1
            db["last_id"] = users_id
            
            f.seek(0)                # Go to start of the file
            json.dump(db, f)         # Overwrite content with new JSON
            f.truncate()             # Clean up any leftover old content

        #print(users_id)
        return users_id
    
    @staticmethod
    def load_users():
        """Load users and passords from a file to list."""
        try:
            with open(admin_users_path, 'r') as f:
                db = json.load(f)
                users = [[x.get("username") for x in db["admins"].values()],[x.get("password") for x in db["admins"].values()]]                
                
        except FileNotFoundError:
            ui.notify("Users file not found", color='negative')
        return users
    
    @staticmethod
    def auth(username, pswd_):
        """Authenticate user."""
        payload = Authentication.load_users()
        users, passwords = payload[0], payload[1]

        if username in users:
            index = users.index(username)
            password = passwords[index]

            return sha512_crypt.verify(pswd_, password)

    @staticmethod
    def logout() -> None:
        """Odhlásit se the user."""
        ui.notify("You are going to log out!")
        app.storage.user.clear()
        ui.navigate.to('/')
    
    @staticmethod
    def logout_admin()-> None:
        """Odhlásit se the admin."""
        ui.notify("You are going to log out!")
        app.storage.user.clear()
        ui.navigate.to('/admin')
    
class Client:

    def __init__(self, reservation_id, secret=None, address=None, name=None, phone=None, term_confirmed=None, term_proposed=None, canceled=None):
        self.secret = secret
        self.address = address
        self.phone = phone
        self.term_proposed = term_proposed or {
                            "date": None,
                            "start": None,
                            "duration": None,
                            "procedure": None
                            }
        self.term_confirmed = term_confirmed
        self.name = name
        self.reservation_id = reservation_id
        self.canceled = canceled

    def gen_secret(self):
        secret = randint(1000, 9999)
        #self.secret = secret
        print(f"Secret generated")
        return secret
    
    def man_reservation(self):
        pass

    def update_initials(self, name=None, phone=None, address=None):
        if name:
            self.name = name
            print(f"updated name: {name}")
        elif phone != None:
            self.phone = phone
            print(f"updated phone: {phone}")
        elif address != None:
            self.address = address
            print(f"updated address: {address}")
    
    def insert_to_db(self):
        """Insert active instance of class User to .json db"""
        with open(db_path, "r+") as f:
            db = json.load(f)
            db.setdefault("clients", {})
            db["clients"][self.reservation_id] = self.to_dict()
            f.seek(0)
            json.dump(db, f, indent=4)
            f.truncate()

    def to_dict(self):
        """Return clients paramaters from class to dict"""
        return {
            "reservation_id": self.reservation_id,
            "address": self.address,
            "phone": self.phone,
            "name": self.name,
            "term_proposed": self.term_proposed,
            "term_confirmed": self.term_confirmed,
            "secret": self.secret
        }
    
    def update_in_db(self):
        """Update specific fields for the client in the .json db"""
        try:
            with open(db_path, "r+") as f:
                db = json.load(f)

                clients = db.get("clients", {})
                reservation_id_str = str(self.reservation_id)

                if reservation_id_str not in clients:
                    print(f"Client ID {self.reservation_id} not found.")
                    return

                # Update only the provided fields
                clients[reservation_id_str].update(self.to_dict())

                f.seek(0)
                json.dump(db, f, indent=4)
                f.truncate()
        except (IOError, json.JSONDecodeError) as e:
            print(f"Error updating client: {e}")
    
    @staticmethod
    def from_dict(data):

        return Client(
            reservation_id=data.get("reservation_id"),
            address=data.get("address"),
            phone=data.get("phone"),
            name=data.get("name"),
            term_proposed=data.get("term_proposed"),
            term_confirmed=data.get("term_confirmed"),
            secret=data.get("secret")
        )
            
    def propose_term(self, procedure=None, date=None, start=None, duration=None):
        if procedure:
            self.term_proposed["procedure"] = procedure
            print(f"updated procedure: {procedure}")
        elif date:
            self.term_proposed["date"] = date
            print(f"updated date: {date}")
        elif start:
            self.term_proposed["start"] = start
            print(f"updated start: {start}")
        elif duration:
            self.term_proposed["duration"] = duration
            print(f"updated duration: {duration}")

    def confirm_term(self, input:bool):
        """
        """
        if input:
            self.term_confirmed
        else: 
            self.term_proposed = input
    
    @staticmethod
    def load_reservation(reservation_id, secret):
        try:
            with open(db_path, "r") as f:
                db = json.load(f)
                reservation = db["clients"].get(str(reservation_id))  # convert ID to string

                if not reservation:
                    print("Client ID not found.")
                    return None

                if reservation["reservation_id"] == int(reservation_id) and reservation["secret"] == int(secret):
                    return Client.from_dict(reservation)
                else:
                    print("Invalid secret.")
                    return None
        except Exception as e:
            print(f"Error loading reservation: {e}")
            return None
        
    def cancel_reservation(self):
            """
            """
            self.canceled = True
            for key in self.term_proposed:
                self.term_proposed[key] = "zrušeno klientem"
            return None

class Admin:
    def __init__(self, id=None, username=None, password=None):
        self.id = id
        self.username = username
        self.password = password
        self.emails = None

    def change_password(self, new_password):
        new_password = sha512_crypt.hash(new_password)
        self.password = new_password
    
    def init_from_db(self):
        try:
            with open(admin_users_path, "r") as f:
                db = json.load(f)
                records = db["admins"].values()
                emails_ = db["admin_emails"]

                for i in records:
                    if i.get("username") == self.username:
                        self.id = i.get("id")
                        self.password = i.get("password")

                self.emails = emails_

        except (IOError, json.JSONDecodeError) as e:
            print(f"Error updating client: {e}")

    def to_dict(self):
        """Return clients paramaters from class to dict"""
        return {
            "id": self.id, 
            "username": self.username,
            "password": self.password
        }
 
    def update_pswd_in_db(self):
        """Update admin password in the .json db"""
        
        try:
            with open(admin_users_path, "r+") as f:
                db = json.load(f)

                admins = db.get("admins", {})
                admin_id_str = str(self.id)

                if admin_id_str not in admins:
                    print(f"Client ID {self.id} not found.")
                    return

                # Update only the provided fields
                admins[admin_id_str].update(self.to_dict())

                f.seek(0)
                json.dump(db, f, indent=4)
                f.truncate()
        except (IOError, json.JSONDecodeError) as e:
            print(f"Error updating client: {e}")

    def change_emails(self, fce, email):
        """
        fce: "del", "add"
        email: deleted or new email
        """
        if fce == "del" and email:
            self.emails.remove(email)
        elif fce == "add" and email:
            self.emails.append(email)
            
    def update_emails_in_db(self):
        try:
            with open(admin_users_path, "r+") as f:
                db = json.load(f)

                admins_emails = db["admin_emails"]

                admins_emails.clear()
                for i in self.emails:
                    admins_emails.append(i)

                f.seek(0)
                json.dump(db, f, indent=4)
                f.truncate()
        except (IOError, json.JSONDecodeError) as e:
            print(f"Error updating emails: {e}")

    @staticmethod
    def __adduser(username, password):
        password = sha512_crypt.hash(password)
        print(password)
        try:
            with open(admin_users_path, "r+") as f:
                db = json.load(f)
                last_id = [x.get("id") for x in db["admins"].values()][-1]

                db.setdefault("admins", {})
                db["admins"][last_id+1] = {"id": last_id+1,
                                   "username": username,
                                    "password": password}
                f.seek(0)
                json.dump(db, f, indent=4)
                f.truncate()
                return password 
                
        except (IOError, json.JSONDecodeError) as e:
            print(f"Error updating client: {e}")

class Calendar:
    def __init__(self, busy_days=None, procedures = None, start_time = None, end_time = None):
        self.busy_days = busy_days
        self.procedures = procedures
        self.start_time = start_time
        self.end_time = end_time

    def init_from_db(self):
        try:
            with open(db_path, "r") as f:
                db = json.load(f)
                records = db["calendar"]
                self.busy_days = records["busy_days"]
                self.procedures = records["procedures"]
                self.start_time = records["start_time"]
                self.end_time = records["end_time"]

        except (IOError, json.JSONDecodeError) as e:
            print(f"Error updating client: {e}")

    def to_dict(self):
        """Return calendar parameters from class to dict"""
        return {
            "busy_days": self.busy_days,
            "procedures": self.procedures,
            "start_time": self.start_time,
            "end_time": self.end_time
        }
    
    def update_in_db(self):
        """Update specific fields for the client in the .json db"""
        
        try:
            with open(db_path, "r+") as f:
                db = json.load(f)
                records = db["calendar"]

                # Update only the provided fields
                records.update(self.to_dict())

                f.seek(0)
                json.dump(db, f, indent=4)
                f.truncate()

        except (IOError, json.JSONDecodeError) as e:
            print(f"Error updating client: {e}")

    def is_unique(self, key, value):
        procedures = self.procedures
        for i in procedures:
            if i[key] == value:
                return False 
        return True

    def update_procedure(self, name, duration, new_name, price, desc):
        if self.is_unique("name", new_name):
            for index, key in enumerate(self.procedures):
                if key["name"] == name:
                    if new_name:
                        name=new_name

                    self.procedures.pop(index)
                    self.procedures.insert(index,{
                                    "name": name,
                                    "duration": duration,
                                    "price": price,
                                    "description": desc}
                                    )
                    return True
        else:
            return False
                                 
    def add_procedure(self, name, duration, price, desc):
        if self.is_unique(key="name", value=name) and name:
            self.procedures.append({"name": name,
                            "duration": duration,
                            "price": price,
                            "description": desc})
            return True
        else:
            return False
    
    def del_procedure(self, name):
        for index, item in enumerate(self.procedures):
            if item["name"] == name:
                print(f"Deleting procedure {name} index: {index}")
                self.procedures.pop(index)
                print(self.procedures)
                
                return True
        else:
            return False
        
    def get_proc_desc(self, name):
        for index, item in enumerate(self.procedures):
            if item["name"] == name:
                return self.procedures[index]["description"] 
    
    @staticmethod
    def overview_list(input):
        """
        input = pending, accepted, procedures
        """
        with open(db_path, "r") as f:
            # Nacist celou db at muzu zpracovat i busy days a wh
            db = json.load(f)
            if input == "pending" or input == "accepted":
                records = db["clients"]
            if input == "procedures":
                records = db["calendar"]["procedures"]              

            output = []          
          
            #Select pending reservations:
            try:
                if input == "pending":
                    for x in records.values():
                        if x["term_confirmed"] is None:
                            # output.append(x["term_proposed"])

                            output.append({"datum": x["term_proposed"]["date"],
                                        "začátek":x["term_proposed"]["start"],
                                        "trvání": x["term_proposed"]["duration"],
                                        "procedura": x["term_proposed"]["procedure"],
                                        "jméno": x["name"],
                                        "id": x["reservation_id"],
                                        "email": x["address"],
                                        "telefon": x["phone"],
                                        "akce": "",
                                        "upozornění":""})

                            # Zkontrolovat jestli datum rezervace neni v minulosti nebo mimo pracovní dobu
                            today = datetime.today()
                                
                            for i in output:
                                if datetime.strptime(i["datum"], "%Y/%m/%d") < today:
                                    i["upozornění"] = "Rezervace v minulosti"                                                                    
            except: pass  
                        
            #Select accepted reservations:
            try:
                if input == "accepted":
                    for x in records.values():
                        if x["term_confirmed"] is True:
                            output.append({"datum": x["term_proposed"]["date"],
                                        "začátek":x["term_proposed"]["start"],
                                        "trvání": x["term_proposed"]["duration"],
                                        "procedura": x["term_proposed"]["procedure"],
                                        "jméno": x["name"],
                                        "id": x["reservation_id"],
                                        "email": x["address"],
                                        "telefon": x["phone"],
                                        "akce": ""})
            except: pass

            if input == "procedures":
                    # print(records)
                    for x in records:
                        output.append(
                        {"název": x["name"],
                         "délka": x["duration"],
                         "cena": x["price"],
                         "popis": x["description"],
                         "akce": ""})            
            return output
        
    @staticmethod
    def update_reservation(id, fce):
        """
        options("accept", "decline", "cancel", "del")
        """
        with open(db_path, "r+") as f:
            db = json.load(f)
            records = db["clients"][str(id)]
            if fce == "accept":
                records["term_confirmed"] = True
                #You can't change your reservation anymore
            elif fce == "decline":
                records["term_confirmed"] = False
                # Your term wasnt approved
            elif fce == "cancel":
                records["term_confirmed"] = None
                #You can choose new term
            elif fce == "delete":
                # TBD remove record
                db["clients"].pop(str(id), None)

            f.seek(0)
            json.dump(db, f, indent=4)
            f.truncate()

    @staticmethod
    def get_available_start(date, duration) -> list:
        with open(db_path, "r") as f:
            db = json.load(f)
        CZ_DAYS_SHORT = ["Po", "Út", "St", "Čt", "Pá", "So", "Ne"]

        def czech_day_short(date_obj):
            return CZ_DAYS_SHORT[date_obj.weekday()]  # 0=pondělí ... 6=neděle
        
        start_config = db["calendar"]["start_time"]
        end_config = db["calendar"]["end_time"]
        records = db["clients"].values()

        date_obj = datetime.strptime(date, "%Y/%m/%d")
        # day_of_week = date_obj.strftime("%a")
        day_of_week = czech_day_short(date_obj)

        start_time = datetime.strptime(start_config[day_of_week], "%H:%M")
        end_time = datetime.strptime(end_config[day_of_week], "%H:%M")

        if (end_time - start_time).total_seconds() < duration * 60:
            return []

        interval = 15
        interval_delta = timedelta(minutes=interval)
        busy_interval = []

        for item in records:
            if item["term_confirmed"] and item["term_proposed"]["date"] == date_obj.strftime("%Y/%m/%d"):
                start = item["term_proposed"]["start"]
                busy_duration = int(item["term_proposed"]["duration"])
                intervals = busy_duration // interval
                busy_interval.append([start, intervals])

        # Build timeline
        timeline = {}
        current_time = start_time
        while current_time <= end_time:
            timeline[current_time.strftime("%H:%M")] = True
            current_time += interval_delta

        for start_str, intervals in busy_interval:
            block_start = datetime.strptime(start_str, "%H:%M")
            for i in range(intervals):
                slot = (block_start + i * interval_delta).strftime("%H:%M")
                timeline[slot] = False

        # Find available slots
        window_size = duration // interval
        time_list = list(timeline.items())
        result = []

        for i in range(len(time_list) - window_size + 1):
            window = time_list[i:i + window_size]
            if all(value for _, value in window):
                result.append(window[0][0])

        return list(dict.fromkeys(result))

    @staticmethod
    def manual_reservation(date, time, duration, procedure, name, phone, email):
        id = Authentication.gen_id()
        # print(id)
        data = {"reservation_id": id,
                "address": email,
                "phone": phone,
                "name": name,
                "term_proposed": {
                    "date": date,
                    "start": time,
                    "duration": duration,
                    "procedure": procedure
                },
                "term_confirmed": True,
                "secret": 0000}
        try:
            with open(db_path, "r+") as f:
                db = json.load(f)
                db.setdefault("clients", {})
                db["clients"][id] = data
                f.seek(0)
                json.dump(db, f, indent=4)
                f.truncate()

            return True
        except:
            return False