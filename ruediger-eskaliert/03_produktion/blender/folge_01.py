"""Folge 1: Rüdiger bringt den Müll raus. Die Szenen stehen in werkzeug.py. Aufruf siehe dort."""
from szenen import *
SCHNITTE = plan([('01',4,s01),('01b',4,s02),('02',3,s03),('03',3,s04),('K1',1,ritual(1,.47)),('04',6,s05),('05',7,s07),('06',8,s08),('07',4,s_schanze),('07b',6,s_jury),('08',7,s10),('K2',2,ritual(2,.95)),('09',3,zoom(2)),('10',5,s11),('11',8,s_flug),('12',4,s_tritt),('12b',4,s_einschlag),('13',6,s15),('14',6,s_welle1),('14b',5,s_welle2),('15',7,s22),('16',9,s23),('17',14,schluss('BRÖTCHEN!\n3 MINUTEN',.27,14))])
ORT = {'01':'VORGARTEN','02':'VORGARTEN','04':'NACHBARSCHAFT','05':'INNENSTADT','06':'MÜLLABFUHR, PAUSE','07':'SKISCHANZE','08':'ÜBER DEN WOLKEN','10':'LEITER','11':'FLUG, REIHE ZWÖLF','12':'NORDSEE','13':'NORDSEE','14':'DEUTSCHLAND','15':'VORGARTEN','16':'VORGARTEN','17':'VORGARTEN'}
# Roter Faden: Entfernung der Tonne bis zur Straße in Metern, von/bis je Einstellung
WEG = {'01':(3,3),'02':(3,3),'04':(3,420),'05':(420,9500),'07':(9500,81000),'08':(81000,93000),'12':(93000,412000),'14':(412000,3),'15':(0,0)}
if __name__ == '__main__': haupt(SCHNITTE)
