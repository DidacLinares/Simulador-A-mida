from esdeveniment import *
from passatger import *
from tren import *
from motorEventsDiscrets import *

'''
Podeu canviar el contingut de la funció de sota i així poder tenir el vostre propi banc de proves, no soc molt
de test així que us poso la versió cutre.
'''

def TDDMola(motor):

    # Arriben quan obre el primer dia, després poden arribar quan ha tancat, de manera que es veu que se'ls envia al següent desti igualment
    temps=12*3600 
    event=TipusEvent.Arribada
    elmeuobjecte=motor.donamObjecte("OF3")

    for i in range(0,200):
        pax = passatger()
        pax.id = i
        if i%2 == 0:
            pax.propietats["tipus"] = "AVE"
        else: 
            pax.propietats["tipus"] = "Rodalies"

        motor.donamObjecte("OF3").programarEsdeveniment(temps+i*10*60,event,pax,elmeuobjecte)
    