
import json
import random
import matplotlib.pyplot as plt

def accioPassatger(probabilitat_consulta,probabilitat_reserva):
        tipus = random.choices(
            ["Consulta", "Reserva"], 
            weights=[probabilitat_consulta, probabilitat_reserva], 
            k=1
        )
        return tipus[0]

def plot(temps_min_consulta,temps_max_consulta,temps_moda_consulta):
    num_samples = 1000000

    samples_triangular = [round(random.triangular(temps_min_consulta*60, temps_max_consulta*60, temps_moda_consulta*60)) for _ in range(num_samples)]

    samples_uniform = [round(random.uniform(temps_min_consulta*60, temps_max_consulta*60)) for _ in range(num_samples)]

    plt.figure(figsize=(14, 6))

    plt.subplot(1, 2, 1)
    plt.hist(samples_triangular, bins=50, alpha=0.6, color='g')
    plt.title('Distribució Triangular')
    plt.xlabel('Temps (segons)')
    plt.ylabel('Freqüència')

    plt.subplot(1, 2, 2)
    plt.hist(samples_uniform, bins=50, alpha=0.6, color='b')
    plt.title('Distribució Uniforme')
    plt.xlabel('Temps (segons)')
    plt.ylabel('Freqüència')

    plt.tight_layout()
    plt.show()

def main():
    with open('OFAV14202.cfg', 'r') as file:
        data_loaded = json.load(file)
    dades = data_loaded["Propietats"]["OF3"]
    probabilitat_consulta = dades["Consulta"]["probabilitat"]

    probabilitat_reserva = dades["Reserva"]["probabilitat"]

    temps_min_consulta = dades["Consulta"]["temps_min"]
    temps_max_consulta = dades["Consulta"]["temps_max"]
    temps_moda_consulta = dades["Consulta"]["moda"]

    count_consulta = 0
    count_reserva = 0

    count_sortir = 0
    count_tren = 0

    count_TO2 = 0
    count_TO4 = 0
    count_TO6 = 0

    random.seed(dades["Seed"])

    for i in range(0,10000):
        accio = accioPassatger(probabilitat_consulta,probabilitat_reserva)
        if(accio == "Consulta"): count_consulta +=1
        else: count_reserva +=1

    for i in range(0,10000):
        desti = random.choice(["Sortir","Seguent"])
        if(desti == "Sortir"): count_sortir +=1
        else: count_tren +=1

        
    for i in range(0,10000):
        desti = random.choice(["TO2","TO4","TO6"])
        if(desti == "TO2"): count_TO2 +=1
        elif(desti == "TO4"): count_TO4 +=1
        else: count_TO6 += 1

    print(f"La probabilitat és de 60% consulta i 40% reserva:")
    print(f" count_consulta: {count_consulta}")
    print(f" count_reserva: {count_reserva}")

    print(f"La probabilitat de sortir de sants i anar a agafar un tren és la mateixa:")
    print(f" count_sortir: {count_sortir}")
    print(f" count_tren: {count_tren}")

    print(f"La probabilitat de anar a qualsevol dels tres torniquets és la mateixa")
    print(f" count_TO2: {count_TO2}")
    print(f" count_TO4: {count_TO4}")
    print(f" count_TO4: {count_TO6}")

    plot(temps_min_consulta,temps_max_consulta,temps_moda_consulta)

if __name__ == "__main__":
    main()