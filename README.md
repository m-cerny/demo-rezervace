# Rezervační systém 

Webová aplikace pro správu rezervací postavená na [NiceGUI](https://nicegui.io/).  
Aplikace umožňuje klientům vytvářet a spravovat rezervace a administrátorům je schvalovat, spravovat procedury a pracovní dobu.
Ukázku aplikace můžete vyzkoušet: 
- [vytvoření rezervace](https://demo-rezervace.redandblack.cz)
- [klientská zóna ](https://demo-rezervace.redandblack.cz/client)
- [admin zóna](https://demo-rezervace.redandblack.cz/dashboard)
- username: demouser
- password: demopassword


---

## ✨ Funkce

### Klientská část
- Výběr procedury, termínu a času.
- Ověření e-mailu pomocí kódu.
- Zobrazení a správa vlastní rezervace (změna, zrušení).
- Notifikace e-mailem.

### Admin část
- Přihlášení administrátora.
- Dashboard pro správu rezervací:
  - Schvalování, zamítání a rušení rezervací.
  - Manuální přidání rezervace.
  - Přehled přijatých a čekajících rezervací.
- Správa procedur (název, cena, délka, popis).
- Správa pracovní doby a dnů volna.
- Správa administrátorských účtů a notifikačních e-mailů.
## 📧 E-maily a notifikace

Aplikace aktivně komunikuje s klienty i administrátory prostřednictvím e-mailových notifikací.  

### 📬 Scénáře notifikací

#### 1. Klient
- **Ověření e-mailu:**  
  Po zadání rezervace dostane klient e-mail s ověřovacím kódem, který musí zadat do aplikace. Tím je zajištěno, že rezervace je spojena s platnou e-mailovou adresou.
- **Potvrzení rezervace:**  
  Po schválení rezervace administrátorem obdrží klient potvrzení s podrobnostmi (datum, čas, procedura, délka). Přílohou e-mailu je ICS soubor pro snadné uložení do klientova kalendáře.
- **Zamítnutí rezervace:**  
  Pokud administrátor rezervaci zamítne, klient je informován o důvodu a má možnost vytvořit si nový termín.
- **Zrušení rezervace:**  
  Pokud rezervaci zruší administrátor nebo klient, klient dostane informaci o zrušení a může si zadat nový termín.
- **Změna rezervace:**  
  Pokud klient změní datum/čas procedury, přijde mu potvrzení o tom, že úprava proběhla a čeká na schválení.

#### 2. Administrátor
- **Nová rezervace:**  
  Správci přijde e-mail s informacemi o nové rezervaci (jméno klienta, procedura, datum, čas).
- **Změna rezervace klientem:**  
  Pokud klient změní datum nebo čas své rezervace, administrátor obdrží upozornění.
- **Ruční přidání rezervace:**  
  Pokud administrátor vytvoří rezervaci ručně přes dashboard, přijde mu notifikační e-mail se shrnutím.

------

## 🐳 Instalace pomocí Dockeru

Aplikaci je možné snadno spustit v kontejneru pomocí Dockeru a Docker Compose.

### 1. Build obrazu

V kořenovém adresáři projektu spusť příkaz:

```bash
docker build -t rezervace-app -f Dockerfile .
```
### 2. Spouštění kontejneru

```
docker run -d \
  --name rezervace \
  -p 8080:8080 \
  -e SITE_TITLE="Název aplikace" \
  -e SMTP_USER="uzivatel@example.com" \
  -e SMTP_PASSWORD="tajneheslo" \
  rezervace-app
```
### 3. Použití Docker Compose

```
docker compose up -d
```


