
from nicegui import ui, app
from backend import Authentication, Client, Admin, Calendar, db_path
import asyncio, json, os
from postman import send_email



"""
todo:

purge databaze:
    - smazat probehle rezervace
    - zresetovat id

"""

primary='#ccb285',     # Warm Gold
secondary='#fffaf4',   # Soft Beige — complements the gold
accent='#725E3D',      # Dark Bronze — adds depth
positive='#4CAF50',    # Standard Green (OK/success)
negative='#C62828',    # Deep Red (errors)
info='#1976D2',        # Calm Blue (info/messages)
warning='#FFB300'      # Amber (warnings)

lang = "cs"
title = os.getenv("SITE_TITLE")

def admin_emails():
    emails = Admin()
    emails.init_from_db()
    return emails.emails

# Add images
app.add_static_files('/images', 'images')

# ----------------- Header -----------------

def header_admin():
    ui.colors(
        primary=primary,
        secondary=secondary,
        accent=accent,
        positive=positive,
        negative=negative,
        info=info,
        warning=warning)
    username = app.storage.user.get('username')
    with ui.header(elevated=True).classes('items-center'):
        with ui.row().classes('w-full items-center justify-between'):
            if username is not None:
                with ui.card().classes('bg-accent text-white'):
                    ui.label(f'Příhlášený uživatel: {username}')
            else:
                ui.label('')  # Acts as a placeholder to maintain layout

            ui.button(on_click=Authentication.logout_admin, icon='logout').classes('bg-accent text-white').props('round')

def header_foooter():
    ui.colors(
        primary=primary,
        secondary=secondary,
        accent=accent,
        positive=positive,
        negative=negative,
        info=info,
        warning=warning)    
    with ui.header().classes('h-24'):
        with ui.link(target="https://blanche-beauty.cz"):
            ui.image("images/logo-small.png").classes('w-24')
    with ui.footer():
        ui.label(f"© 2025 {title}")

# ----------------- Reservation Page -----------------
@ui.page("/", reconnect_timeout=30)
def landing_page():
    ui.colors(
        primary=primary,
        secondary=secondary,
        accent=accent,
        positive=positive,
        negative=negative,
        info=info,
        warning=warning)
    ui.query('body').style('background-image: url("images/bg.png")') 

    client = Client(reservation_id=Authentication.gen_id())

    cal = Calendar()
    procedures_init = cal.init_from_db() #initialize class instance from db
    procedures_names = [name["name"] for name in cal.procedures]
    procedures_duration = [duration["duration"] for duration in cal.procedures]
    busy_days = cal.busy_days
    js_array = json.dumps(busy_days) # transformed for ui.date
    time_container = None  # UI container to hold the dynamic time select
    ui.run_javascript('setInterval(() => fetch("/"), 5000)') # je to jeste nutne??

    header_foooter()

    def on_procedure_select(e):
        procedure_select = e.value
        #Set duration based on selected procedure
        for i in cal.procedures:
            if i["name"] == procedure_select:
                #print(i["duration"])
                duration = i["duration"]
                client.propose_term(duration=duration)

        client.propose_term(procedure=procedure_select)
        
    def on_start_select(e):
        time_select = e.value
        client.propose_term(start=time_select)
        print(client.term_proposed)
        

    def on_date_change(e):
        if client.term_proposed["duration"]:
            date_str = str(e.value)
            client.propose_term(date=date_str)
            update_time_selection()
        else:
            ui.notify("Musíte vybrat preceduru!")


    def verify_email(code_entered):
                    if str(code_entered) == str(client.secret):
                        print("Email ověřen")
                        # You can redirect here or continue the process
                        # ui.navigate.to("/client")
                        client.insert_to_db()
                        email_validation.visible = False
                        ui.notify("Byl vám odeslán e-mail s dalšími instrukcemi", type='positive')
                        send_email(to_address=client.address,
                                   template="welcome",
                                   content={"name": client.name,
                                            "id": client.reservation_id})
                        send_email(to_address=admin_emails(), template="notify_client", content={"name":client.name,
                                                                                                        "date": client.term_proposed["date"],
                                                                                                        "start": client.term_proposed["start"],
                                                                                                        "procedure": client.term_proposed["procedure"]})
                        result.visible = True
                    else:
                        print("Incorrect code")
                        ui.notify("Špatný kód", type='negative')


    
    with ui.stepper().props('vertical').classes('w-full h-full bg-secondary') as stepper:
        
        def step_1():
            if selected_procedure.value:
                stepper.next()
            else:
                ui.notify('Vyberte proceduru', type='warning')
        
        def step_2():
            if client.term_proposed["date"] is not None:
                stepper.next()
            else:
                ui.notify('Vyberte datum a čas!', type='warning')
        
        def step_3():
            if user_phone.value and user_name.value and address_input.value:
                client.address = address_input.value
                client.name = user_name.value
                client.phone = user_phone.value
                client.secret = client.gen_secret()
                # print(client.address, client.secret)
                send_email(client.address, 
                           template="verification_code",
                            content={"code": client.secret})
                
                # stepper.next()
                stepper.visible = False
                email_validation.visible = True
            else:
                ui.notify('Vložte iniciály', type='warning')

        with ui.step('Vyberte proceduru'):
            selected_procedure = ui.select(
                options=list(procedures_names),
                label='Vyberte proceduru',
                clearable=True,
                on_change=lambda e: on_procedure_select(e)
            ).classes('min-w-40 max-w-96')
            with ui.stepper_navigation():                
                ui.button('Pokračovat', on_click=step_1)
                
        with ui.step('Vyberte datum'):
            selection_date = ui.date(on_change=on_date_change,
                                mask="YYYY/MM/DD").props(
                                    f""":options='date => !{js_array}.includes(date)'""").style('transform: scale(0.9)')
            #Select time
            def update_time_selection():
                time_container.clear()
                with time_container.classes('w-3/4'):
                    available_times = cal.get_available_start(
                        date=client.term_proposed["date"],
                        duration=client.term_proposed["duration"])

                    if available_times:
                        ui.select(
                            options=available_times,
                            label='Vyberte začátek',
                            clearable=True,
                            on_change=lambda e: on_start_select(e)
                        ).classes('w-full')
                    else:
                        ui.label("Nejsou dostupné časy.")

            with ui.card_section().classes('w-[300px]'):
                time_container = ui.column()  # This is where time selector will dynamically appear
                with ui.stepper_navigation():
                    ui.button('Zpět', on_click=stepper.previous)
                    ui.button('Pokračovat', on_click=step_2)
         
        with ui.step('Iniciály'):
            user_name = ui.input(label="Vaše jméno:",validation={'Moc krátké!': lambda value: len(value) > 3})
            user_phone = ui.input(label="Váš telefon:")
            address_input = ui.input('Váš e‑mail address')
            with ui.stepper_navigation():
                    ui.button('Zpět', on_click=stepper.previous)
                    ui.button('Pokračovat', on_click=step_3)

    with ui.card() as email_validation:
        code_input=ui.input("Vložte ověřovací kód")
        confirm_button = ui.button("Ověřit email", on_click=lambda: verify_email(code_input.value))
        email_validation.visible = False
                
    with ui.card().classes('w-3/4 bg-secondary') as result:
        ui.label(" Vaše žádost čeká na schválení!")
        ui.label("Pro úpravu vaši rezervace navštivte klientskou zónu:") 
        ui.link("http://rezervace.blanche-beauty.cz/client", "http://rezervace.blanche-beauty.cz/client") 
        ui.label( "Pro přihlášení použijte vaše ID:")
        ui.label(f"{client.reservation_id}").classes('font-bold text-2xl')
        ui.label("a ověřovací kód z předešlého e-mailu.")
        ui.label("Těšíme se na vás!")
        ui.button("Odhlásit se", on_click=lambda: ui.navigate.to("/"))
        result.visible = False
        
                
@ui.page("/client")
def client_page():
    """
    todo: 
    """
    ui.colors(
        primary=primary,
        secondary=secondary,
        accent=accent,
        positive=positive,
        negative=negative,
        info=info,
        warning=warning)
    header_foooter()
    ui.query('body').style('background-image: url("images/bg.png")')

    emails = Admin()
    admin_email = emails.init_from_db()
    admin_email = emails.emails

    def on_login():
        """runs when user insert correct reservation ID and secret"""
        

        def on_cancel():
            """runs when cancel button is clicked"""
            #client.term_proposed = False
            client.cancel_reservation()
            ui.notify("Vybrali jste zrušení rezervace", type="positive")
            reservation_details.update_rows(rows=rows_res_detail())
            client.update_in_db()

        def on_start_select(e):
            time_select = e.value
            client.propose_term(start=time_select)
        
        try:
            # Instance of Client based on db.json
            client = Client.load_reservation(reservation_id=int(user_id.value), secret=int(user_secret.value))
            

            if client:
                user_id.visible = False
                user_secret.visible = False
                confirm_login.visible = False
                login.style('width: 750px')

                def rows_res_detail():
                    if client.term_confirmed:
                        confirmed = "Potvrzeno"
                    else: confirmed = "Čeká na schválení"
                    return [{"datum": client.term_proposed["date"],
                            "začátek": client.term_proposed["start"],
                            "trvání": client.term_proposed["duration"],
                            "procedura": client.term_proposed["procedure"],
                            "status": confirmed,
                            "zrušit": ""}]

                async def on_confirm():
                    """runs when client confirm changes"""

                    # create instance based on original .json db data
                    original_reservation = Client.load_reservation(reservation_id=int(user_id.value), secret=int(user_secret.value))

                    # compares data of actual client and original db data 
                    if original_reservation.to_dict() != client.to_dict():
                        client.update_in_db()
                        send_email(to_address=admin_emails(), template="notify_client", content={"name":client.name,
                                                                                            "date": f'Změna termínu!{client.term_proposed["date"]}',
                                                                                            "start": client.term_proposed["start"],
                                                                                            "procedure": client.term_proposed["procedure"]})
                        reservation_details.update_rows(rows=rows_res_detail())
                        ui.notify("Vaše úpravy byly zpracovány", type="warning")
                        await asyncio.sleep(4)
                    else:
                        ui.notify("Nic nebylo změněno", type="negative")

                # dialog for cancel
                with ui.dialog() as dialog, ui.card():
                    ui.label('Jste si jistý?')
                    with ui.row():
                        ui.button('Ano', on_click=lambda: dialog.submit('Yes'))
                        ui.button('Ne', on_click=lambda: dialog.submit('No'))
                        
                async def show():
                    result = await dialog
                    if result == "Yes":
                        on_cancel()

                with ui.expansion("Detaily klienta", icon="person").classes('border'):
                    ui.table(rows=[{
                                "ID": client.reservation_id,
                                "Adresa": client.address,
                                "Telefon": client.phone}])
                    
                with ui.expansion("Detaily rezervace", icon="perm_contact_calendar").classes('border'):    
                    with ui.table(rows=rows_res_detail(),) as reservation_details:
                        reservation_details.add_slot(
                            f'body-cell-zrušit', """
                            <q-td :props="props">
                                <q-btn @click="$parent.$emit('decline', props)" icon="close" flat dense color='red'/>
                            </q-td>
                        """)
                        reservation_details.on('decline', lambda msg: show())

                if client.term_confirmed is not True:
                    cal = Calendar()
                    procedures_init = cal.init_from_db() #initialize class instance from db
                    busy_days = cal.busy_days
                    js_array = json.dumps(busy_days) # transformed for ui.date
                    def on_date_change(e):
                        if client.term_proposed["duration"]:
                            date_str = str(e.value)
                            client.propose_term(date=date_str)
                            update_time_selection()
                        else:
                            ui.notify("Musíte vybrat proceduru")

                    with ui.expansion('Vyberte nový termín', icon='edit_calendar').classes('border'):
                            if client.term_confirmed is None:
                                with ui.grid():
                                    #Select date
                                    selection_date = ui.date(on_change=on_date_change,
                                                    mask="YYYY/MM/DD").props(
                                                            f""":options='date => !{js_array}.includes(date)'"""
                                                            )                                        
                                    #Select time
                                    def update_time_selection():
                                        time_container.clear()
                                        with time_container:

                                            available_times = cal.get_available_start(
                                                date=client.term_proposed["date"],
                                                duration=client.term_proposed["duration"]
                                            )

                                            if available_times:
                                                ui.select(
                                                    options=available_times,
                                                    label='Select Start',
                                                    clearable=True,
                                                    on_change=lambda e: on_start_select(e)
                                                )
                                            else:
                                                ui.label("Není volný čas")
                                    with ui.card():
                                        ui.label("Vyberte začátek:")
                                        time_container = ui.column()  # This is where time selector will dynamically appear
                            ui.button("Potvrdit úpravy", on_click=on_confirm).classes('relative-center')
                    with ui.expansion("Nápověda", icon="help_outline") as tooltip:
                        ui.label("V klientské zóně můžete vidět stav a detaily vaší rezervace. " \
                        "Dokud není rezervace ve stavu SCHVÁLENO, lze změnit termín rezervace. " \
                        "Informaci o změně stavu dostanete také e-mailem")
                else:
                    with ui.card():
                        ui.label("Vaše rezervace je již schválena. Nelze změnit datum.")     
                # ui.separator()
                ui.button("Odhlásit se", on_click=lambda e: ui.navigate.to("/logout"))               
            else:
                ui.notify("Špatné ID nebo bezpečnostní kód", color="negative")
        except ValueError:
            ui.notify("Vložte správný číselný kód.", color="negative")
        
    with ui.card().style('height: 100%; width: 200px').classes('bg-secondary')as login:
        with ui.card_section():
            user_id = ui.input("Vaše ID")
            user_secret = ui.input("Váš bezpečnostní kód")   
            with ui.card_section(): 
                confirm_login = ui.button("Potvrdit", on_click=on_login)

@ui.page("/logout")
def logout_page():

    Authentication.logout()


@ui.page("/admin")
def admin_page():
    header_admin()
    ui.colors(
        primary=primary,
        secondary=secondary,
        accent=accent,
        positive=positive,
        negative=negative,
        info=info,
        warning=warning)
           
    def try_login(username, password):
        if Authentication.auth(username, password):
            app.storage.user.update({'username': username, 'authenticated': True, 'admin': True})
            loged_user = Admin(username=app.storage.user.get("username"))
            login.visible = False
            ui.navigate.to("/dashboard")
            
        else:
            ui.notify('Špatné uživatelské jméno nebo heslo', color='negative')    

    with ui.card().classes('absolute-center') as login:
        username_input = ui.input('Uživatelské jméno').on('keydown.enter',
                                        lambda e: try_login(username_input.value, password_input.value))
        password_input = ui.input('Heslo', password=True, password_toggle_button=True).on(
            'keydown.enter', lambda e: try_login(username_input.value, password_input.value))
        ui.button('Log in', on_click=lambda e: try_login(username_input.value, password_input.value))

@ui.page("/dashboard")
def dashboard_page():
    """
    todo:

    """
    ui.colors(
        primary=primary,
        secondary=secondary,
        accent=accent,
        positive=positive,
        negative=negative,
        info=info,
        warning=warning)
    header_admin()
    loged_user = Admin(username=app.storage.user.get("username"))
    is_admin = app.storage.user.get('admin')
    loged_user.init_from_db()
    cal = Calendar()
    cal.init_from_db()
    busy_days = cal.busy_days

    # cal = Calendar()
    # procedures_init = cal.init_from_db() #initialize class instance from db
    # procedures_names = [name["name"] for name in cal.procedures]
    # procedures_duration = [duration["duration"] for duration in cal.procedures]

    #Restrict for admins
    if is_admin is not True:
        print("Nejste administrátor")
        ui.navigate.to("/admin")
        return

    def on_date_change(e):
        selected_dates = e.value if e.value else []
        # print(f"User selected: {selected_dates}")
        busy_days[:] = selected_dates
        busy.update()
    
    def update_confirm():
        name = selected_name.value
        if name == "":
            name = False
        duration = duration_slider.value

        if name:
            if cal.update_procedure(name, duration=duration, new_name=new_name_input.value, price=new_price.value, desc=editor.value):
                cal.update_in_db()
                table_procedures.update_rows(rows=cal.overview_list("procedures"))
                dialog_procedures.close()
            else:
                ui.notify("Jméno už existuje")
        else:
            ui.notify("Není vybrána procedura.")

    def man_reservation(date, time, duration, procedure, name, phone, email):
        if date and time and duration and procedure and name and phone and email:
            if cal.manual_reservation(date, time, duration, procedure, name, phone, email):
                ui.notify("OK", type="positive")
                table_accepted.update_rows(rows=cal.overview_list(input="accepted"))
                dialog_man_rez.close()
                content = {"name": name,
                            "id": "Manuálně přidáno",
                            "date": date,
                            "start": time,
                            "procedure": procedure,
                            "status": "schváleno"}
                
                send_email(to_address=email, template="reservation_status", content=content)
                send_email(to_address=admin_emails(), template="notify_admin", content=content)
            else: ui.notify("Chyba", type="negative")
        
        else: ui.notify("Vyplňte všechny údaje!", type="negative")

   
    def create_on_confirm():
        name = create_name_input.value
        if name == "":
            name = False
            
        if cal.add_procedure(create_name_input.value, create_duration_slider.value, create_price.value, desc=create_desc.value):
            cal.update_in_db()
            table_procedures.update_rows(rows=cal.overview_list("procedures"))
            add_procedure_dialog.close()
        else: 
            if name:
                ui.notify(f"Název procedury: {create_name_input.value} je už použit")
            else:
                ui.notify("Vložte název procedury")
    
    def on_action(msg, fce):
        msg = msg.args

        # This is not nice at all
        try:
            id, date, duration, start, email, name, procedure =(msg["row"]["id"]), (msg["row"]["datum"]), (msg["row"]["trvání"]), (msg["row"]["začátek"]), (msg["row"]["email"]), (msg["row"]["jméno"]), (msg["row"]["procedura"])
        except: pass

        if fce == "accept":
            if start in Calendar.get_available_start(date, duration):
                Calendar.update_reservation(id, fce)
                ui.notify("Schváleno", type='positive')
                status = "Schváleno"
                content = {"name": name,
                            "id": id,
                            "date": date,
                            "start": start,
                            "procedure": procedure,
                            "status": status}
                
                send_email(to_address=email, template="reservation_status", content=content)
                send_email(to_address=admin_emails(), template="notify_admin", content=content)
            else:
                # print("term is not epmty!")
                ui.notify("Termín není dostupný", type='negative')

        elif fce == "delete":
            Calendar.update_reservation(id, fce)
            ui.notify(f"Rezervace id: {id} byla smazána ", type="warning")

        elif fce == "decline" or fce == "cancel":
            Calendar.update_reservation(id, fce)
            ui.notify(fce, type='warning')
            if fce == "decline":
                status = "Zamítnuto"
            else: status = "Zrušeno"
            send_email(to_address=email, template="reservation_status", content={"name": name,
                                                                                 "id": id,
                                                                                 "date": date,
                                                                                 "start": start,
                                                                                 "procedure": procedure,
                                                                                 "status": status})
        elif fce =="proc_delete":
            del_name = (msg["row"]["název"])
            if cal.del_procedure(name=del_name):
                ui.notify(f"Mažu proceduru {del_name}", type="warning")
                # table_procedures.update_rows(rows=cal.overview_list("procedures"))
                cal.update_in_db()
            else: ui.notify ("chyba", type="negative")

        elif fce == "email_delete":
            email_to_delete = (msg["row"]["emaily"])
            loged_user.change_emails("del", email_to_delete)
            ui.notify(f"Mažu ze seznamu: {email_to_delete}")
            loged_user.update_emails_in_db()

            new_rows = [{"emaily": i, "akce": ""} for i in loged_user.emails]
            emails_table.update_rows(rows=new_rows)
           
        table_accepted.update_rows(rows=cal.overview_list(input="accepted"))
        table_pending.update_rows(cal.overview_list(input="pending"))
        table_procedures.update_rows(rows=cal.overview_list(input="procedures"))
        emails_table.update_rows(rows=emails_rows)
    

    async def show_dialog(msg: str, fce: str):
        dialog = ui.dialog()
        with dialog, ui.card():
            ui.label(f'Opravdu chete pokračovat: {fce}?')
            with ui.row():
                ui.button('Ano', on_click=lambda: dialog.submit('Yes'))
                ui.button('Ne', on_click=lambda: dialog.submit('No'))

        result = await dialog
        if result == 'Yes':
            on_action(msg, fce)
            
    selected_procedure = {
    'name': '',
    'duration': 0,
    'price': 0
    }

    selected_wh = {
    'day': '',
    'start_h': 0,
    'start_m': 0,
    'end_h': 0,
    'end_m': 0
    }

    with ui.dialog() as dialog_procedures, ui.card():
        
        selected_name = ui.input("Název").bind_value(selected_procedure, 'název')
        ui.label().bind_text_from(selected_procedure, 'název')
        selected_name.visible = False
        
        new_name_input = ui.input("Přejmenovat proceduru")

        ui.label("Změna délky trvání [min]:")
        duration_slider = ui.slider(min=15, max=120, value=None, step=15).bind_value(selected_procedure, 'délka')
        ui.label().bind_text_from(duration_slider, 'value')
                
        ui.label("Cena [czk]")
        new_price = ui.slider(min=300, max=3000, value=None, step=100).bind_value(selected_procedure, 'cena')
        ui.label().bind_text_from(new_price, 'value')

        editor = ui.editor(placeholder="Přidat popis") 
        

        # del_checkbox = ui.checkbox('Smazat procedure')
        # ui.label('Check!').bind_visibility_from(del_checkbox, 'value')

        ui.button('Potvrdit', on_click=update_confirm)
    
    def open_dialog(e, table):
        row = e.args['row']

        if table == "table_procedures":
            selected_procedure['název'] = row['název']
            selected_procedure['délka'] = row['délka']
            selected_procedure['cena'] = row['cena']
            dialog_procedures.open()
            editor.set_value(cal.get_proc_desc(row["název"]))

        if table == "table_wh":
            start = str(row["start"]).split(":")
            start_h, start_m = start[0], start[1]
            end = str(row["end"]).split(":")
            end_h, end_m = end[0], end[1]

            selected_wh["day"] = row["day"]
            selected_wh["start_h"] = start_h
            selected_wh["start_m"] = start_m
            selected_wh["end_h"] = end_h
            selected_wh["end_m"] = end_m
            dialog_wh.open()

    def rows_wh():
        table_days = cal.start_time
        table_end = cal.end_time
        table_days, table_start, table_end = [i for i in table_days.keys()], [i for i in table_days.values()], [i for i in table_end.values()]
        return [{"day": table_days[i], "start": table_start[i], "end": table_end[i]} for i, value in enumerate(table_days)]

    def update_wh():
        cal.start_time[f"{selected_wh['day']}"] = f"{start_h.value}:{start_m.value}"
        cal.end_time[f"{selected_wh['day']}"] = f"{end_h.value}:{end_m.value}"
        table_wh.update_rows(rows=rows_wh())
        cal.update_in_db()
        dialog_wh.close()
    
    with ui.dialog() as dialog_wh, ui.card():
        with ui.grid(columns=2):
            with ui.card_section():
                ui.label("Zvolte začátek")
                with ui.row():
                    start_h = ui.select(options=[str(h).zfill(2) for h in range(0, 24)]).bind_value(selected_wh, 'start_h')
                    start_m = ui.select(options=[str(m).zfill(2) for m in range(0, 46, 15)]).bind_value(selected_wh, 'start_m')
            with ui.card_section():
                ui.label("Zvolte konec")
                with ui.row():
                    end_h = ui.select(options=[str(h).zfill(2) for h in range(0, 24)]).bind_value(selected_wh, 'end_h')
                    end_m = ui.select(options=[str(m).zfill(2) for m in range(0, 46, 15)]).bind_value(selected_wh, 'end_m')
        
        ui.button("Potvrdit", on_click=update_wh)


    # ----------------- Pending overview -----------------
    with ui.expansion('Čekající rezervace', icon='hourglass_top').classes('w-1/3').style('min-width: 300px'):
        pending_list = cal.overview_list(input="pending")
        with ui.grid():
            with ui.table(rows=pending_list) as table_pending:
                    table_pending.add_slot(f'body-cell-akce', """
                <q-td :props="props">
                    <q-btn @click="$parent.$emit('accept', props)" icon="done" flat dense color='green'>
                                           <q-tooltip>Sachválit</q-tooltip> 
                        </q-btn>
                    <q-btn @click="$parent.$emit('decline', props)" icon="close" flat dense color='red'>
                                           <q-tooltip>Zamítnout</q-tooltip>
                                           </q-btn>
                </q-td>
            """)
                    table_pending.on('accept', lambda msg: show_dialog(msg, 'accept'))
                    table_pending.on('decline', lambda msg: show_dialog(msg, 'decline'))
            with ui.expansion("Nápověda") as tooltip:
                ui.label("Seznam rezervaci čekajicích na schválení nebo zrušení.")
                with ui.grid().classes("grid-cols-[auto,1fr] items-start gap-x-2 gap-y-2"):
                    ui.button(icon="done", color="green").classes("w-[10px] h-[12px] ")
                    ui.label("Schválení rezervace. Klientovi i správci bude odesláno potvrzení e-mailem. Klient si už nemůže zvolit nový termín. Položka bude přesunuta do tabulky přijatých rezervací")
                with ui.grid().classes("grid-cols-[auto,1fr] items-start gap-x-2 gap-y-2"):
                    ui.button(icon="close", color="red").classes("w-[10px] h-[12px]")
                    ui.label("Zamítnutí rezervace. Klientovi bude odesláno potvrzení o zamítnutí e-mailem. Klient si už nemůže zvolit nový termín. Položka bude smazána.")                

    # ----------------- Accepted overview -----------------
    with ui.expansion('Přijaté rezervace', icon='event_available').classes('w-1/3').style('min-width: 300px'):
        with ui.dialog() as dialog_man_rez:
            client = Client(reservation_id=Authentication.gen_id())
            with ui.card():
                with ui.grid():
                    with ui.input('Datum') as date:
                        with ui.menu().props('no-parent-event') as menu:
                            with ui.date(mask="YYYY/MM/DD").bind_value(date):
                                with ui.row().classes('justify-end'):
                                    ui.button('Zavřít', on_click=menu.close).props('flat')
                        with date.add_slot('append'):
                            ui.icon('edit_calendar').on('click', menu.open).classes('cursor-pointer')
                with ui.grid():
                    with ui.input('Čas') as time:
                        with ui.menu().props('no-parent-event') as menu:
                            with ui.time().bind_value(time):
                                with ui.row().classes('justify-end'):
                                    ui.button('Zavřít', on_click=menu.close).props('flat')
                        with time.add_slot('append'):
                            ui.icon('access_time').on('click', menu.open).classes('cursor-pointer')
                with ui.grid():
                    procedure = ui.input(placeholder="Název procedury")
                with ui.grid():
                    ui.label("Trvání [min]")
                    man_duration_slider = ui.slider(min=30, max=240, step=30).classes('w-full')
                    ui.label().bind_text_from(man_duration_slider, 'value')
                with ui.grid():
                    name = ui.input(placeholder="Jméno")
                with ui.grid():
                    phone = ui.input(placeholder="Telefon")
                with ui.grid():
                    email = ui.input(placeholder="E-mail")
                with ui.grid():
                    confirm = ui.button("Potvrdit", on_click=lambda: man_reservation(date=date.value,
                                                                                     time=time.value,
                                                                                     procedure=procedure.value, 
                                                                                     duration=man_duration_slider.value,
                                                                                     name=name.value,
                                                                                     phone=phone.value,
                                                                                     email=email.value))

        with ui.grid():
            with ui.table(rows=cal.overview_list(input="accepted")).style('min-width: 600px width: 100%') as table_accepted:
                    table_accepted.add_slot(f'body-cell-akce', """
               <q-td :props="props"> <q-btn @click="$parent.$emit('cancel', props)" icon="close" flat dense color="red" > <q-tooltip>Zrušit</q-tooltip> </q-btn> <q-btn @click="$parent.$emit('delete', props)" icon="delete" flat dense color="blue" > <q-tooltip>Smazat</q-tooltip> </q-btn> </q-td>
            """)
                    table_accepted.add_slot('bottom-row', """
                    <q-tr>
                        <q-td colspan="100%">
                            <q-btn @click="$parent.$emit('add')" 
                                icon="add" 
                                flat 
                                dense 
                                color="green">
                                <q-tooltip>Přidat rezervaci</q-tooltip>
                            </q-btn>
                        </q-td>
                    </q-tr>
                """)
                    table_accepted.on('cancel', lambda msg: show_dialog(msg, 'cancel'))
                    table_accepted.on('delete', lambda msg: show_dialog(msg, 'delete'))
                    table_accepted.on('add', lambda: dialog_man_rez.open())

            with ui.expansion("Nápověda") as tooltip:
                ui.label("Seznam schválených rezervací.")
                with ui.grid().classes("grid-cols-[auto,1fr] items-start gap-x-2 gap-y-2"):
                    ui.button(icon="close", color="red").classes("w-[10px] h-[12px]")
                    ui.label("Stornování už schválené rezervace. Klientovi bude odesláno potvrzení e-mailem. " \
                    "Klient si může zvolit nový termín a čekat na nové schválení.")
                with ui.grid().classes("grid-cols-[auto,1fr] items-start gap-x-2 gap-y-2"):
                    ui.button(icon="delete", color="blue").classes("w-[10px] h-[12px]")
                    ui.label("Odstranění rezervace z databáze. Uživateli ani správci nepříjde upozornění emailem. " \
                    "Slouží pro čištění databáze. Pokud nebyla rezervace stornována, klient se o smazání nedozví.")
                with ui.grid().classes("grid-cols-[auto,1fr] items-start gap-x-2 gap-y-2"):
                    ui.button(icon="add", color="green").classes("w-[10px] h-[12px]")
                    ui.label("Přidat manuálně rezervaci. Při zadávání rezervace se nebere v potaz pracovní doba," \
                    " dny volna ani neprobíhá kontrola, jestli termín už není zarezervován. " \
                    "Po zadání rezervace nebude vybraný termín dostupný pro rezervaci klientům. " \
                    "Upozornění emailem pro správce i uživatele.")
    # ----------------- Procedure setup -----------------
    with ui.expansion('Nastavení procedur', icon='settings').classes('w-1/3').style('min-width: 300px'):
        with ui.grid(rows=2):
            
            with ui.table(columns=[{"name":"name", 'label': 'NÁZEV', 'field': 'název'},
                          {"name":"duration", 'label': 'DÉLKA', 'field': 'délka'},
                          {"name":"price", 'label': 'CENA', 'field': 'cena'},
                          {"name":"description", 'label': "POPIS", 'field': "popis"},
                          {"name":"actions", 'label': 'ÚPRAVA', 'field': 'úprava'}],
                        rows=cal.overview_list("procedures")).classes('wrap-cells w-full') as table_procedures:
                table_procedures.add_slot(f'body-cell-actions', """
                <q-td :props="props">
                    <q-btn @click="$parent.$emit('update', props)" icon="build" flat dense color="grey">
                     <q-tooltip>Upravit</q-tooltip>
                    </q-btn>
                <q-btn @click="$parent.$emit('delete', props)" icon="delete" flat dense color="blue" > 
                                          <q-tooltip>Smazat</q-tooltip> </q-btn>
                </q-td>
                """)
                table_procedures.add_slot('bottom-row', """
                    <q-tr>
                        <q-td colspan="100%">
                            <q-btn @click="$parent.$emit('add')" 
                                icon="add" 
                                flat 
                                dense 
                                color="green">
                                <q-tooltip>Přidat proceduru</q-tooltip>
                            </q-btn>
                        </q-td>
                    </q-tr>
                """)
                table_procedures.add_slot('body-cell-description', """
                <q-td :props="props" class="max-w-[200px] truncate">
                    {{ props.value }}
                </q-td>
                """)
                table_procedures.on('update', lambda e: open_dialog(e, "table_procedures"))
                table_procedures.on('delete', lambda msg: show_dialog(msg, "proc_delete"))
                table_procedures.on('add', lambda:add_procedure_dialog.open())
             
            
            with ui.dialog() as add_procedure_dialog:    
                with ui.card(align_items="start").classes("border-solid p-4 gap-3"):
                    create_name_input = ui.input("Název nové procedury")

                    with ui.grid(columns=2).classes("items-center gap-2"):
                        ui.label("Trvání [min]")
                        create_duration_slider = ui.slider(min=15, max=120, step=15).classes('w-full')
                        ui.label().bind_text_from(create_duration_slider, 'value')

                    with ui.grid(columns=2).classes("items-center gap-2"):
                        ui.label("Cena [CZK]")
                        create_price = ui.slider(min=300, max=3000, step=100).classes('w-full')
                        ui.label().bind_text_from(create_price, 'value')
                    create_desc = ui.editor(placeholder="Přidat popis") 

                    ui.button("Vytvořit novou proceduru", on_click=create_on_confirm).classes("mt-2")
            

            # ui.button("Přidat proceduru", on_click=add_procedure_dialog.open).classes("w-[140px] h-[52px]")  


    # ----------------- Busy Days -----------------  
    with ui.expansion('Zvolte kdy nepracujete', icon='event_busy').classes('w-1/3').style('min-width: 300px'):
        with ui.grid():
            with ui.card() as busy:
                ui.date(
                    value=busy_days,
                    on_change=on_date_change,
                    mask="YYYY/MM/DD"
                ).props('multiple')
                ui.button("Potvrdit", on_click=cal.update_in_db)
            with ui.expansion("Nápověda") as tooltip:
                with ui.grid().classes("grid-cols-[auto,1fr] items-start gap-x-2 gap-y-2"):
                        ui.label("Zvolte dny, kdy nepracujete. Klient během rezervace nemá možnost si v tyto dny vybrat termín.")

    # ----------------- Working Hours ----------------- 
    with ui.expansion('Nastavení pracovní doby', icon='schedule').classes('w-1/3').style('min-width: 300px'):
        with ui.table(columns=[{"name":"day", 'label': 'DEN', 'field': 'day'},
                          {"name":"start", 'label': 'ZAČÁTEK', 'field': 'start'},
                          {"name":"end", 'label': 'KONEC', 'field': 'end'},
                          {"name":"actions", 'label': 'ÚPRAVA', 'field': 'actions'}],
                 rows=rows_wh()).classes('w-full').style('min-width: 500px max-width: 800px') as table_wh:
            table_wh.add_slot(f'body-cell-actions', """
                <q-td :props="props">
                    <q-btn @click="$parent.$emit('update', props)" icon="build" flat dense color='grey'/>
                </q-td>
            """)
            table_wh.on('update', lambda e: open_dialog(e, "table_wh"))

    # ----------------- Administration ----------------- 
    with ui.expansion('Administrace', icon='key').classes('w-1/3').style('min-width: 300px'):
        with ui.grid():
            with ui.card() as change_password:
                pasword_input = ui.input("Nové heslo", on_change=lambda e: loged_user.change_password(pasword_input.value))
                confirm_button = ui.button("Potvrdit", on_click=loged_user.update_pswd_in_db)

            emails_rows = [{"emaily": i, "akce": ""} for i in loged_user.emails]
            
            with ui.dialog() as dialog_add_email:
                with ui.card():
                    add_email = ui.input("Přidejte email")
                    def on_confirm():
                        loged_user.change_emails("add", add_email.value)
                        loged_user.update_emails_in_db()

                            # vytvoř znovu rows z aktuálních emailů
                        new_rows = [{"emaily": i, "akce": ""} for i in loged_user.emails]
                        emails_table.update_rows(rows=new_rows)

                        dialog_add_email.close()
                    ui.button("Potvrdit", on_click=on_confirm)



            with ui.table(rows=emails_rows, title="Adresy pro notifikace") as emails_table:
                emails_table.add_slot(f'body-cell-akce', """
                    <q-td :props="props">   
                        <q-btn @click="$parent.$emit('delete', props)" icon="delete" flat dense color="blue" > 
                                            <q-tooltip>Smazat</q-tooltip> </q-btn>
                    </q-td>
                    """)
                emails_table.add_slot('bottom-row', """
                    <q-tr>
                        <q-td colspan="100%">
                            <q-btn @click="$parent.$emit('add')" 
                                icon="add" 
                                flat 
                                dense 
                                color="green">
                                <q-tooltip>Přidat e-mail</q-tooltip>
                            </q-btn>
                        </q-td>
                    </q-tr>
                """)
                emails_table.on('delete', lambda msg: show_dialog(msg, "email_delete"))
                emails_table.on('add',  lambda msg: dialog_add_email.open())


ui.run(
    language=lang,
    storage_secret="adsfadfoiiuoiuif",
    favicon="images/favicon.svg",
    title=title,
    reload=True)