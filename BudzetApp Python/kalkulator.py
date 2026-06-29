import mysql.connector
import pandas as pd
from datetime import datetime
import json


DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "password",
    "database": "budget"
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def load_data():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM unos ORDER BY datum")
    results = cursor.fetchall()

    cursor.close()
    connection.close()
    return results

def load_dataJSON():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM unos ORDER BY datum")
    results = cursor.fetchall()
    # columns = [description[0] for description in cursor.description]
    # columns = [desc[0] for desc in cursor.description]
    # rows = cursor.fetchall()

    # Convert to list of dictionaries
    # results = [dict(zip(columns, row)) for row in rows]

    # Convert to JSON
    # json_output = json.dumps(results, indent=2, default=str)
    # print(json_output)
    cursor.close()
    connection.close()

    jsonString=json.dumps(results, default=str, ensure_ascii=False)
    data=json.loads(jsonString)

    
    # return results
    return data

def spremanjeJSONuJSON():
    spremljeniJSON=load_dataJSON()

    with(open("budzetKalkulator.json", "w")) as fileJ:
        fileJ.write(json.dumps(spremljeniJSON, indent=2, default=str))

def insert_entry(entry):
    connection = get_connection()
    cursor = connection.cursor()

    sql = """
    INSERT INTO unos (datum, iznos, kategorija, vrsta)
    VALUES (%s, %s, %s, %s)
    """

    values = (
        entry["datum"],
        entry["iznos"],
        entry["kategorija"],
        entry["vrsta"]
    )

    cursor.execute(sql, values)
    connection.commit()

    cursor.close()
    connection.close()


def delete_entry(entry):
    connection = get_connection()
    cursor = connection.cursor()

    sql = """
    DELETE FROM unos WHERE id = %s 
    """

    #valueId=(entry["id"],)
    cursor.execute(sql, (entry,))
    connection.commit()

    cursor.close()
    connection.close()


def drop_table():
    connection = get_connection()
    cursor = connection.cursor()

    sql = """
    TRUNCATE TABLE unos
    """

    cursor.execute(sql)
    connection.commit()

    cursor.close()
    connection.close()

def calculate_balance(entries):
    income = 0
    expense = 0

    for e in entries:
        if e["vrsta"] == "prihod":
            income += float(e["iznos"])
        else:
            expense += float(e["iznos"])

    return income - expense

#KALKULATOR TROŠKOVA
def calculate_expense(entries):
    expense = 0

    for e in entries:
        if e["vrsta"] == "trošak":
            expense += float(e["iznos"])            

    return expense

#KALKULATOR PRIHODA
def calculate_income(entries):
    income = 0

    for e in entries:
        if e["vrsta"] == "prihod":
            income += float(e["iznos"])

    return income

#KLAKULATOR MAX i MIN TROŠKOVA/PRIHODA
def calculate_min_max_avg(entries):
    lines=[]

    br_trosak=0
    income_trosak=0
    br_prihod=0
    income_prihod=0

    lista_trosak=[]
    lista_prihod=[]

    for e in entries:
        if e["vrsta"] == "prihod":
            income_prihod += float(e["iznos"])
            br_prihod+=1
            lista_prihod.append(e["iznos"])
        else:
            br_trosak+=1
            income_trosak += float(e["iznos"])
            lista_trosak.append(e["iznos"])

    if income_trosak==0:
        avg_trosak=0
        min_trosak=0
        max_trosak=0
    else:
        avg_trosak=income_trosak/br_trosak
        min_trosak=min(lista_trosak)
        max_trosak=max(lista_trosak)

    

    if income_prihod==0:
        avg_prihod=0
        min_prihod=0
        max_prihod=0
    else:
        avg_prihod=income_prihod/br_prihod
        min_prihod=min(lista_prihod)
        max_prihod=max(lista_prihod)
    

    lines.append(avg_trosak)
    lines.append(avg_prihod)
    lines.append(max_trosak)
    lines.append(min_trosak)
    lines.append(max_prihod)
    lines.append(min_prihod)


    # return "\n".join(lines)
    return lines


#MONTH
def filter_by_month(entries, year, month):
    result = []

    for e in entries:
        if e["datum"].year == year and e["datum"].month == month:
            result.append(e)

    return result

def filter_by_monthJSON(entries, year, month):
    result = []

    for e in entries:
        datum=datetime.fromisoformat(e["datum"]).date()
        # datum = datetime.strptime(e["datum"], "%Y-%m-%d").date()
        # if e["datum"].year == year and e["datum"].month == month:
        #     result.append(e)
        if datum.year == year and datum.month == month:
                    result.append(e)
    return result

def print_monthly_report(entries, year, month):
    # print(f"\nIZVJEŠTAJ ZA {month}/{year}")
    # print("-" * 50)

    # if not entries:
    #     print("Nema zapisa za odabrani mjesec.")
    #     return

    # for e in entries:
    #     print(
    #         f"{e['datum']} | "
    #         f"{e['vrsta']:7} | "
    #         f"{float(e['iznos']):8.2f} | "
    #         f"{e['kategorija']}"
    #     )

    # print("-" * 50)
    # print(f"Balans za ovaj mjesec iznosi: {calculate_balance(entries):.2f} (€)")

    lines = []
    lines.append(f"\nIZVJEŠTAJ ZA {month}/{year}")
    lines.append("-" * 50)

    if not entries:
        lines.append("Nema zapisa za odabrani mjesec.")
        return "\n".join(lines)
    
    for e in entries:
        lines.append(
            f"{e['datum']} | "
            f"{e['vrsta']:7} | "
            f"{float(e['iznos']):8.2f} | "
            f"{e['kategorija']}"
        )
    lines.append("-" * 50)
    lines.append(f"\nBalans za ovaj mjesec iznosi: {calculate_balance(entries):.2f} (€)")

    return "\n".join(lines)


def print_TroskoviPrihod_mjesec(entries, month):
    lines=[]

    lines.append(f"\nPODJELA TROŠKOVA U mjesecu {month}.:")
    lines.append(f"TOŠKOVI: {calculate_expense(entries):.2f} € \t\tPRIHODI: {calculate_income(entries):.2f}€\n")

    min_max_avg=calculate_min_max_avg(entries)

    lines.append(
        f"TROŠKOVI: min: {float(min_max_avg[3]):.2f}€\t\t Max: {float(min_max_avg[2]):.2f}€\t\t AVG: {float(min_max_avg[0]):.2f}€"
    )

    lines.append(
        f"PRIHODI: min: {float(min_max_avg[5]):.2f}€\t\t Max:  {float(min_max_avg[4]):.2f}€\t\t AVG: {float(min_max_avg[1]):.2f}€"
    )

    return "\n".join(lines)




#YEAR
#Sadržaj po GODINI
def filter_by_year(entries, year):
    result = []

    for e in entries:
        if e["datum"].year == year:
            result.append(e)

    return result

def filter_by_yearJSON(entries, year):
    result = []

    for e in entries:
        datum=datetime.fromisoformat(e["datum"]).date()
        if datum.year == year:
            result.append(e)

    return result

def print_year_report(entries, year):
    # print(f"\nIZVJEŠTAJ ZA CIJELU GODINU {year}.")
    # print("-" * 50)

    # if not entries:
    #     print("Nema zapisa za odabranu godinu.")
    #     return

    # for e in entries:
    #     print(
    #         f"{e['datum']} | "
    #         f"{e['vrsta']:7} | "
    #         f"{float(e['iznos']):8.2f} | "
    #         f"{e['kategorija']}"
    #     )

    # print("-" * 50)
    # print(f"Ukupni Balans za cijelu godinu {year}. : {calculate_balance(entries):.2f}€")
    # print(f"PODJELA TROŠKOVA U GODINI: {year}.")
    # print(f"TOŠKOVI: {calculate_expense(entries):.2f}€ \t\tPRIHODI: {calculate_income(entries):.2f}€")
    lines = []

    lines.append(f"\nIZVJEŠTAJ ZA CIJELU GODINU {year}.")
    lines.append("-" * 50)

    if not entries:
        lines.append("Nema zapisa za odabranu godinu.")
        return "\n".join(lines)

    for e in entries:
        lines.append(
            f"{e['datum']} | "
            f"{e['vrsta']:7} | "
            f"{float(e['iznos']):8.2f} | "
            f"{e['kategorija']}"
        )

    lines.append("-" * 50)
    lines.append(
        f"\nUkupni Balans za cijelu godinu {year}. : {calculate_balance(entries):.2f}€"
    )
    lines.append(
        f"\nPODJELA TROŠKOVA U GODINI: {year}."
    )
    lines.append(
        f"TOŠKOVI: {calculate_expense(entries):.2f}€\t\t PRIHODI: {calculate_income(entries):.2f}€\n"
    )

    min_max_avg=calculate_min_max_avg(entries)

    lines.append(
        f"TROŠKOVI: min: {float(min_max_avg[3]):.2f}€\t\t Max: {float(min_max_avg[2]):.2f}€\t\t AVG: {float(min_max_avg[0]):.2f}€"
    )

    lines.append(
        f"PRIHODI: min: {float(min_max_avg[5]):.2f}€\t\t Max:  {float(min_max_avg[4]):.2f}€\t\t AVG: {float(min_max_avg[1]):.2f}€"
    )

    return "\n".join(lines)


#BRISANJE PODATAKA
def brisanjePodatakaIspis(entries, year, month):
    print(f"\nOdaberite index podatka koji želite izbrisati ZA {month}/{year}")
    #print("-" * 50)
    print("Index\t Datum\t\tVrsta troška\tIznos troška\tKategorija")
    if not entries:
        print("Nema zapisa za odabrani mjesec.")
        return

    for e in entries:
        print(
            f"{e['id']} \t| "
            f"{e['datum']} \t| "
            f"{e['vrsta']:7} \t| "
            f"{float(e['iznos']):8.2f} \t| "
            f"{e['kategorija']}"
        )
    #print("-" * 50)

def brisanjePodatakaUnos(entries):
    
    while True:
      izbor = input("Izbriši cijelu bazu ili pojedini podatak koristeći index (1-Cijela baza, 2-Pojedini član): ")
      if izbor == "1":
          izbor = input("\nJeste li sigurni da želite izbrisati cijelu bazu podataka(1 - BRIŠI, 0 - ODUSTAJEM): ")
          if izbor == "1":
            drop_table()
            print("\nIZBRISALI STE CIJELU BAZU PODATAKA!!!!!!!")
            break
          elif izbor == "0":
              print("\nOdustali ste od brisanja baze, dobra odluka")
              break
      elif izbor == "2":
            year = int(input("Godina: "))
            month = int(input("Mjesec: "))
            # entries = load_data()
            monthly = filter_by_month(entries, year, month)
            brisanjePodatakaIspis(monthly, year, month)
            id = input("Index: ")
            print_IzbrisanogPodatka(entries, id)
            delete_entry(id)
            print("Zapis uspješno izbrisan iz baze.")
          
            break
      elif izbor == "0":
          break
      else:
          print("Pogrešan unos. Odaberi 1 ili 2. Za izlaz odaberi 0")

def print_IzbrisanogPodatka(entries, index):
    print(f"\nIzbrisani podatak iz baze:")
    
    index=int(index)

    for e in entries:
        if(e["id"]==index):
            print(
                f"{e['id']} - "
                f"{e['datum']} - "
                f"{e['vrsta']:7} - "
                f"{float(e['iznos']):8.2f} - "
                f"{e['kategorija']}"
            )
            break


#4 - Sažetak potrošnje
def sadrzajBaze():
    print("Ispis SADRŽAJA:")   
    while True:
      izbor = input("Ispis cijelog sadržaja po godini ili mjesecu (Godina, Mjesec): ")
      if izbor == "Godina" or izbor=="godina" or izbor=="g":
        yearUnos = int(input("Godina: "))
        entries = load_data()
        yearFilter = filter_by_year(entries, yearUnos)
        print(print_year_report(yearFilter, yearUnos))
        
        break
      
      elif izbor == "Mjesec" or izbor=="mjesec" or izbor=="m":
        year = int(input("Godina: "))
        month = int(input("Mjesec: "))
        entries = load_data()
        monthly = filter_by_month(entries, year, month)
        print(print_monthly_report(monthly, year, month))
        print(print_TroskoviPrihod_mjesec(monthly, month)) 
        
        break
      else:
          print("Pogrešan unos. Odaberi Godina ili Mjesec.") 
    

#SPREMANJE U TXT DATOTEKU
def spremanjeTXT():

    while True:
        izbor = input("Spremanje tablice u TXT(Godina, Mjesec): ")
        if izbor == "Godina" or izbor=="godina" or izbor=="g":
            yearUnos = int(input("Godina: "))
            entries = load_dataJSON()
            yearFilter = filter_by_yearJSON(entries, yearUnos)
            # print_year_report(yearFilter, yearUnos)

            # file=open("godisnjiIzvjestaj.txt", 'w')

            text = print_year_report(yearFilter, yearUnos)

            with open("godisnjiIzvjestaj.txt", "w", encoding="utf-8") as f:
                f.write(text)

            # for e in entries:
            #     ispis=f"{e['datum']} | "
            #     f"{e['vrsta']:7} | "
            #     f"{float(e['iznos']):8.2f} | "
            #     f"{e['kategorija']}"

            # file.write(print_year_report)
                
            # file.close()

            print("Podaci su uspješno spremljeni u godisnjiIzvjestaj.txt datoteku")
            break
        elif izbor == "Mjesec" or izbor=="mjesec" or izbor=="m":
            yearUnos = int(input("Godina: "))
            month = int(input("Mjesec: "))
            entries = load_dataJSON()
            monthly = filter_by_monthJSON(entries, yearUnos, month)
            # print_monthly_report(monthly, year, month)
            # print_TroskoviPrihod_mjesec(monthly, month) 

            # file=open("mjesecniIzvjestaj.txt", 'w')

            text = print_monthly_report(monthly, yearUnos, month)
            text2=print_TroskoviPrihod_mjesec(monthly, month)
            with open("mjesecniIzvjestaj.txt", "w", encoding="utf-8") as f:
                # f.write("\n\n".join([text, text2]))
                f.write(text)
                f.write("\n")
                f.write(text2)


            # file=open("mjesecniIzvjestaj.txt", 'w')
            # file.write(print_monthly_report)
            # file.write(print_TroskoviPrihod_mjesec)
            # file.close()

            print("Podaci su uspješno spremljeni u mjesecniIzvjestaj.txt datoteku")
            break
        elif izbor == "0":
            print("IZLAZAK iz spremanja budzeta u datoteku")
            break
        else: 
            print("Došlo je do greške, ponovite unos ili izađite naredbom 0")
            continue


def spremanjeEX():
    while True:
        izbor = input("Spremanje u tablicu XLSX(Godina, Mjesec): ")
        if izbor == "Godina" or izbor=="godina" or  izbor=="g":
            yearUnos = int(input("Godina: "))
            entries = load_dataJSON()
            yearFilter = filter_by_yearJSON(entries, yearUnos)

            text = print_year_report(yearFilter, yearUnos)

            # lines = text.split("\n")
            # df = pd.DataFrame({"Izvještaj": lines})
            # df.to_excel("godisnjiIzvjestaj.xlsx", index=False)

            # df = pd.DataFrame(yearFilter)
            # df.to_excel("godisnjiIzvjestaj.xlsx", index=False)
            min_max_avg=calculate_min_max_avg(yearFilter)

            df_data = pd.DataFrame(yearFilter)
            summary = pd.DataFrame({
                "Opis": ["Ukupni balans", "Ukupni troškovi", "Ukupni prihodi", "minTrosak", "maxTrosak", "avgTrosak", "minPrihod", "maxPrihod", "avgPrihod"],
                "Iznos (€)": [
                    calculate_balance(yearFilter),
                    calculate_expense(yearFilter),
                    calculate_income(yearFilter),
                    float(min_max_avg[3]),
                    float(min_max_avg[2]),
                    float(min_max_avg[0]),
                    float(min_max_avg[5]),
                    float(min_max_avg[4]),
                    float(min_max_avg[1])

                ]
            })

            with pd.ExcelWriter("godisnjiIzvjestaj.xlsx", engine="openpyxl") as writer:
                df_data.to_excel(writer, index=False, startrow=0)
                summary.to_excel(writer, index=False, startrow=len(df_data) + 3)



            print("Podaci su uspješno spremljeni u godisnjiIzvjestaj.xlsx datoteku")
            break

        elif izbor == "Mjesec" or izbor=="mjesec" or izbor=="m":
            yearUnos = int(input("Godina: "))
            month = int(input("Mjesec: "))
            entries = load_dataJSON()
            monthly = filter_by_monthJSON(entries, yearUnos, month)
            # text=print_monthly_report(monthly, yearUnos, month)
            # text2=print_TroskoviPrihod_mjesec(monthly, month)

            # df=pd.DataFrame(text)
            # df.to_excel("mjesecniIzvjestaj.xlsx", index=False)

            min_max_avg=calculate_min_max_avg(monthly)
            
            df_data = pd.DataFrame(monthly)
            summary = pd.DataFrame({
                "Opis": ["Balans mjeseca", "Troškovi mjeseca", "Prihodi mjeseca", "minTrosak", "maxTrosak", "avgTrosak", "minPrihod", "maxPrihod", "avgPrihod"],
                "Iznos (€)": [
                    calculate_balance(monthly),
                    calculate_expense(monthly),
                    calculate_income(monthly),
                    float(min_max_avg[3]),
                    float(min_max_avg[2]),
                    float(min_max_avg[0]),
                    float(min_max_avg[5]),
                    float(min_max_avg[4]),
                    float(min_max_avg[1])
                ]
            })

            with pd.ExcelWriter("mjesecniIzvjestaj.xlsx", engine="openpyxl") as writer:
                df_data.to_excel(writer, index=False, startrow=0)
                summary.to_excel(writer, index=False, startrow=len(df_data) + 3)

            print("Podaci su uspješno spremljeni u mjesecniIzvjestaj.xlsx datoteku")
            break

        elif izbor == "0":
            print("IZLAZAK iz spremanja budzeta u datoteku")
            break

        else: 
            print("Došlo je do greške, ponovite unos ili izađite naredbom 0")
            continue



def show_menu():
    print("\n--- KUĆNI BUDŽET ---")
    print("1 - Dodaj prihod/trošak")
    print("2 - Prikaži balans")
    print("3 - Mjesečni izvještaj")
    print("4 - Sažetek potrošnje")
    print("5 - Ispis potrošnje u txt/excel")
    print("6 - Brisanje podataka")
    print("0 - Izlaz")


def add_entry():
    datum = input("Datum (YYYY-MM-DD): ")
    iznos = input("Iznos: ")
    kategorija = input("Kategorija: ")
    while True:
      izbor = input("Vrsta (1-prihod, 2-trošak): ")
      if izbor == "1":
          vrsta = "prihod"
          break
      elif izbor == "2":
          vrsta = "trošak"
          break
      else:
          print("Pogrešan unos. Odaberi 1 ili 2.")

    entry = {
        "datum": datum,
        "iznos": float(iznos),
        "kategorija": kategorija,
        "vrsta": vrsta
    }

    insert_entry(entry)
    print("Zapis spremljen u bazu.")


def main():
    while True:
        show_menu()
        choice = input("Odabir: ")

        spremanjeJSONuJSON()

        if choice == "1":
            add_entry()

        elif choice == "2":
            entries = load_data()
            print("Trenutni balans (€):", format(calculate_balance(entries), '.2f'))

        elif choice == "3":
            year = int(input("Godina: "))
            month = int(input("Mjesec: "))
            entries = load_data()
            monthly = filter_by_month(entries, year, month)
            print(print_monthly_report(monthly, year, month))

        elif choice =="4":
            sadrzajBaze()
            # load_dataJSON()

        elif choice=="5":
            
            while True:
                izborSpremanja=input("Spremite svoju tablicu u txt ili excel datoteku (txt / ex): ")
                if izborSpremanja=="txt" or izborSpremanja=="t":
                    spremanjeTXT()
                    print("Podaci su uspješno spremljeni u Tekstualnu datoteku")
                    break
                elif izborSpremanja=="excel" or izborSpremanja=="ex" or izborSpremanja=="e": 
                    spremanjeEX()
                    print("Podaci su uspješno spremljeni u Excel datoteku")
                    break

                elif izborSpremanja=="0":
                    print("IZLAZAK iz spremanja budzeta u datoteku")
                    break

                else:
                    print("Došlo je do greške, ponovite unos ili izađite naredbom 0")
                    continue

        elif choice == "6":
            # year = int(input("Godina: "))
            # month = int(input("Mjesec: "))
            entries = load_data()
            # monthly = filter_by_month(entries, year, month)
            #brisanjePodatakaIspis(monthly, year, month)
            brisanjePodatakaUnos(entries)

        elif choice == "0":
            print("Izlaz iz programa.")
            break

        else:
            print("Pogrešan unos!")


if __name__ == "__main__":
    main()
