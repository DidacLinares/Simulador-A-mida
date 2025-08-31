from objecteSimulacio import *
from motorEventsDiscrets import *
from enumeracions import *
import json
import random

class OFAV14202(objecteSimulacio):

    def __init__(self,motor,parametres):
        super(OFAV14202, self).__init__(motor,parametres)
        with open('OFAV14202.cfg', 'r') as file:
            data_loaded = json.load(file)
        params=parametres.split(",")
        dades = data_loaded["Propietats"][self._nom]
        
        # Atributs de la instància:

        self.seed = dades["Seed"]

        self.temps_min_consulta = dades["Consulta"]["temps_min"]
        self.temps_max_consulta = dades["Consulta"]["temps_max"]
        self.temps_moda_consulta = dades["Consulta"]["moda"]
        self.probabilitat_consulta = dades["Consulta"]["probabilitat"]

        self.temps_min_reserva = dades["Reserva"]["temps_min"]
        self.temps_max_reserva = dades["Reserva"]["temps_max"]
        self.temps_moda_reserva = dades["Reserva"]["moda"]
        self.probabilitat_reserva = dades["Reserva"]["probabilitat"]

        self.temps_paciencia = dades["Paciencia"]["temps"]
        self.hora_obertura = int(int(params[3]))
        self.hora_tancament = int(int(params[4]))

        self.torniquets = list(dades["Seguents Rodalies"].values())
        self.arcs = list(dades["Seguents AVE"].values())
        self.tancant = False
        self.persones_cansades_desperar = 0
        self.persones_consulta = 0
        self.persones_reserva = 0
        self.total_persones = 0
        self.cua = []
        self.darrer_estat = None
        self.max_cua = 0

    def __repr__(self):
        return self._nom

    # Es processen els esdeveniments segons l'estat actual i el tipus d'esdeveniment. Si l'esdeveniment és d'Arribada, també es
    # determina si el passatger vol fer una consulta o una reserva i es recull el estadístic total_persones.
    def tractarEsdeveniment(self, event):
        self.darrer_estat=self.get_estat()
        if(self.get_estat() == Estat.TANCAT):
            if(event.tipus == TipusEvent.Obre):
                self.processarObertura(event)
                return
            if(event.tipus == TipusEvent.Arribada):
                event.entitat.propietats["accioOficina"] = self.accioPassatger()
                self.total_persones += 1
                self.enviarASeguent(event)
                return
            
        if (self.get_estat()==Estat.LLIURE):
            if (event.tipus==TipusEvent.Arribada):
                event.entitat.propietats["accioOficina"] = self.accioPassatger()
                self.total_persones += 1
                self.processarArribadaLliure(event)
                return
            if(event.tipus == TipusEvent.Tanca):
                self.processarTancament(event)
                return
        
        if (self.get_estat()==Estat.ATENENT):
            if (event.tipus==TipusEvent.Arribada):
                event.entitat.propietats["accioOficina"] = self.accioPassatger()
                self.total_persones += 1
                self.processarArribadaATENENT(event) 
                return
            if(event.tipus == TipusEvent.Tanca):
                self.processarTancament(event)
                return
            if(event.tipus == TipusEvent.FiAtencio):
                self.processarFiAtencio(event)
                return
            if(event.tipus == TipusEvent.FiPaciencia):
                self.processarFiPaciencia(event)
                return

        pass      

    # Es programa el pròxim esdeveniment tanca amb el temps que queda
    # perquè sigui l'hora de tancar i es passa a l'estat LLIURE.
    def processarObertura(self,event):
        temps = (self.hora_tancament-self.hora_obertura)*60*60
        self.programarEsdeveniment(temps,TipusEvent.Tanca,event.entitat,self)
        self.set_estat(Estat.LLIURE)

    # Es programa el següent esdeveniment d'obertura amb el temps que queda per tornar a obrir
    # i si està en estat LLIURE, passa a estat TANCAT, si no vol dir que està atenent
    # algú i hi pot haver cua (estat ATENENT), per tant, només es deixa d'acceptar gent a la cua 
    # i no canvia d'estat.
    def processarTancament(self,event):
        temps = ((24-self.hora_tancament)+self.hora_obertura)*60*60
        self.programarEsdeveniment(temps,TipusEvent.Obre,event.entitat,self)
        if (self.get_estat() == Estat.LLIURE) :
            self.set_estat(Estat.TANCAT)
        else:
            self.tancant = True

    # Es mira que vol fer el passatger, i segons això s'envia a fer la consulta o reserva i es passa a l'estat ATENENT.    
    def processarArribadaLliure(self,event):
        if(event.entitat.propietats["accioOficina"] == "Consulta"):
            self.processarConsulta(event.entitat)
            self.set_estat(Estat.ATENENT)
            return
        else:
            self.processarReserva(event.entitat)
            self.set_estat(Estat.ATENENT)
            return
        
    # Com el passatger ha arribat quan ja s'està atenent algú, si no ha passat l'hora de tancar i
    # la cua no està completa, el passatger s'afegeix a la cua. També es recull l'estadístic max_cua.
    def processarArribadaATENENT(self,event):
        if((not self.tancant) and len(self.cua) < 10):
            self.cua.append(event.entitat)
            if len(self.cua) > self.max_cua: self.max_cua = len(self.cua)
            self.programarEsdeveniment(self.temps_paciencia*60,TipusEvent.FiPaciencia,event.entitat,self)
        else: 
            self.enviarASeguent(event)

    # Es recull els estadístics persones_consulta o persones_reserva segons el que ha fet el passatger,
    # i s'envia al passatger al següent element. Després, si hi ha passatgers a la cua,
    # s'elimina un de la cua i s'envia a fer la consulta o reserva.
    # Si no hi ha ningú a la cua, es passa a estat LLIURE si no ha passat l'hora de tancar,
    # i si aquesta ha passat es passa a l'estat TANCAT.
    def processarFiAtencio(self,event):
        if event.entitat.propietats["accioOficina"] == "Consulta": self.persones_consulta += 1
        else: self.persones_reserva +=1
        self.enviarASeguent(event)
        if(len(self.cua) > 0):
            entitat = self.cua.pop(0)
            if(entitat.propietats["accioOficina"] == "Consulta"):
                self.processarConsulta(entitat)
            else:
                self.processarReserva(entitat)
        elif (not self.tancant) :
            self.set_estat(Estat.LLIURE)
        else :
            self.tancant = False
            self.set_estat(Estat.TANCAT)

    # Es mira si el passatger encara és a la cua, i si encara hi és, s'elimina de la cua,
    # es recull l'estadístic persones_cansades_desperar i s'envia al següent element.
    def processarFiPaciencia(self,event):
        if event.entitat in self.cua:
            self.cua.remove(event.entitat)
            self.persones_cansades_desperar += 1
            self.enviarASeguent(event)

    # Es programa l'esdeveniment FiAtencio 
    # segons el temps mínim, màxim i moda d'una consulta amb una distribució triangular.
    def processarConsulta(self,entitat):
        delta= round(random.triangular(self.temps_min_consulta*60, self.temps_max_consulta*60,self.temps_moda_consulta*60))
        self.programarEsdeveniment(delta,TipusEvent.FiAtencio,entitat,self)
    
    # Es programa l'esdeveniment FiAtencio 
    # segons el temps mínim, màxim i moda d'una reserva amb una distribució triangular.
    def processarReserva(self,entitat):
        delta= round(random.triangular(self.temps_min_reserva*60, self.temps_max_reserva*60,self.temps_moda_reserva*60))
        self.programarEsdeveniment(delta,TipusEvent.FiAtencio,entitat,self)

    # Es decideix que vol fer el passatger a l'oficina segons les probabilitats que hi ha de que sigui una consulta o una reserva.
    def accioPassatger(self):
        tipus = random.choices(
            ["Consulta", "Reserva"], 
            weights=[self.probabilitat_consulta, self.probabilitat_reserva], 
            k=1
        )
        return tipus[0]
    
    # Es decideix on s'envia al passatger, amb una mateixa probabilitat de que el passatger vulgui agafar un tren o de 
    # sortir caminant de Sants, i si va a agafar un tren, segons quin tipus de passatger sigui, AVE o Rodalies, anirà als arcs 
    # o torniquets, i anirà a qualsevol arc o torniquet amb la mateixa probabilitat.
    def enviarASeguent(self,event):
        desti = random.choice(["Sortir", "Seguent"])   
        if(desti == "Sortir"): self.programarEsdeveniment(0,TipusEvent.Arribada,event.entitat,self.motor.donamObjecte(""))
        else :
            if event.entitat.propietats.get("tipus") == "AVE":
                desti = random.choice(self.arcs)   
                self.programarEsdeveniment(0,TipusEvent.Arribada,event.entitat,self.motor.donamObjecte(desti))
            elif event.entitat.propietats.get("tipus") == "Rodalies":
                desti = random.choice(self.torniquets)   
                self.programarEsdeveniment(0,TipusEvent.Arribada,event.entitat,self.motor.donamObjecte(desti))
            else: self.programarEsdeveniment(0,TipusEvent.Arribada,event.entitat,self.motor.donamObjecte(""))
        
    def iniciSimulacio(self):
        super(OFAV14202, self).iniciSimulacio()
        random.seed(self.seed)
        self.set_estat(Estat.TANCAT)
        self.programarEsdeveniment(self.hora_obertura*60*60,TipusEvent.Obre,None,self)

    def summary(self):
        print(f"Summary de {self._nom} :")
        print(f"Estat final:{ self.get_estat()}")
        print("Estadistics:")
        print(f"Total persones que volen anar a l'oficina: {self.total_persones }")
        print(f"Cua màxima: {self.max_cua}")
        print(f"Persones que s'han cansat d'esperar: {self.persones_cansades_desperar}")
        print(f"Persones ateses: {self.persones_consulta + self.persones_reserva}")
        print(f"Consultes realitzades: {self.persones_consulta}")
        print(f"Reserves realitzades: {self.persones_reserva}")


    def trace(self,esdeveniment):
        return "Temps {} ".format(esdeveniment.tempsExecucio)+" "+str(self)+" a "+str(self.darrer_estat)+ " rep "+ str(esdeveniment.tipus)+" passa a "+str(self.get_estat()) 
