#!/usr/bin/env python
# -*- coding: utf-8 -*-

import socket
import sys
import time
import math
import requests
import locale
import os
import gpiozero

# Import der Funktionen
from tinkerforge.ip_connection import IPConnection
from tinkerforge.bricklet_ambient_light_v2 import BrickletAmbientLightV2
from tinkerforge.bricklet_humidity import BrickletHumidity
from tinkerforge.bricklet_barometer import BrickletBarometer
from tinkerforge.brick_master import BrickMaster
from tinkerforge.bricklet_lcd_20x4 import BrickletLCD20x4
from datetime import datetime

def system_shutdown():
    os.system("sudo poweroff")

if __name__ == "__main__":
    
    HOST = "192.168.178.25"
    PORT = 4223
    
    MasterUID = "6xEDUW"
    ipcon = IPConnection()
    master = BrickMaster(MasterUID, ipcon)  # Create device object
    ipcon.connect(HOST, PORT)
    master.disable_wifi2_status_led()
    # ipcon = IPConnection() # Create IP connection
    # ipcon.connect(HOST, PORT) # Connect to brickd
    UID = "AAA" # Change XYZ to the UID of your LCD 20x4 Bricklet
    ipcon = IPConnection()
    lcd = BrickletLCD20x4(UID, ipcon) # Create device object
    ipcon.connect(HOST, PORT) # Connect to brickd
    lcd.backlight_on()    
    shutdown_button = gpiozero.Button(3, hold_time=1)
    shutdown_button.when_held = system_shutdown
    
    while True:
        ansicht = 1
        while ansicht < 5:
            if ansicht ==1:
                print(ansicht)
                text = '                    '                
                lcd.write_line(0, 0, text)
                lcd.write_line(1, 0, text)               
                lcd.write_line(2, 0, text)                
                lcd.write_line(3, 0, text)                
        
                # Leistung PV-Anlage
                
                url="http://192.168.178.113/config/xmlapi/state.cgi?sid=hwvVLiMcFhWOZNVO&datapoint_id=36071"
                response=requests.get(url)
                response_from_server=response.text
                search_string = "value"
                start_index = response.text.index(search_string)+7
                length=5
                PVLeistung = response_from_server[start_index:start_index+length]
                print(PVLeistung)
                text = 'PV-Aktuell    %5.1fW' % float(PVLeistung)
                lcd.write_line(0, 0, text)
                
                # Luftdruck

                BrickletBarometerUID = "vKb" # UID aus dem Brick Viewer für das Barometer
                # Verbindung herstellen
                # ipcon = IPConnection()
                tempBricklet = BrickletBarometer(BrickletBarometerUID, ipcon)
                # ipcon.connect(HOST, PORT)
                Luftdruck = tempBricklet.get_air_pressure()/1000
                # anpassen des gemessenen Luftdrucks von Wiesbaden bezogen auf Meereshöhe
                # dazu wird die Temperatur benötigt
                r = requests.get("http://192.168.178.113/config/xmlapi/state.cgi?sid=hwvVLiMcFhWOZNVO&datapoint_id=16082")
                search_string = "value"
                start_index = r.text.index(search_string)+7
                length=5
                Aussentemperatur = r.text[start_index:start_index+length]
                temperatureK= float(Aussentemperatur) + 273.15   
                print(Luftdruck)
                print(Aussentemperatur)
                print(temperatureK)
                # home_alt=160                         # Höhe des Standorts
                # temperature_gradient = 0.0065        # Standard-Temperaturgradient
                Luftdruck = Luftdruck * (temperatureK / (temperatureK + 160 * 0.0065)) ** -5.255             
                print("Luftdruck: " + str(Luftdruck) + " mB")
                text = 'Luftdruck   %6.1fmB' % float(Luftdruck)
                lcd.write_line(1, 0, text)               

                
                
                # Co² Küche

                url = "http://192.168.178.47/data"
                response=requests.get(url)
                response_from_server=response.text
                print(response_from_server)
                string1 = "Co2"
                string2 = response_from_server
                breite = 10 # Breite des LCD Feldes
                text = f"{string1:<{breite}}{string2:>{breite}}"
                # text = 'Co2  ' + response_from_server.rjust()
                print(text)
                lcd.write_line(2, 0, text)
               

                # Luftfeuchtigkeit innen
                HumidityUID = "xAM"
                tempHumidity = BrickletHumidity(HumidityUID, ipcon)
                Luftfeuchtigkeit_innen = tempHumidity.get_humidity()
                text = 'I-Luftfeuchte  %4.0f%%' % (Luftfeuchtigkeit_innen/10.0)
                lcd.write_line(3, 0, text)
                
                time.sleep(25)               
                
            if ansicht ==2:
                print(ansicht)
                text = '                    '
                lcd.write_line(0, 0, text)
                lcd.write_line(1, 0, text)               
                lcd.write_line(2, 0, text)                
                lcd.write_line(3, 0, text)                
                # Außentemperatur Fernsehzimmer
                
                r = requests.get("http://192.168.178.113/config/xmlapi/state.cgi?sid=hwvVLiMcFhWOZNVO&datapoint_id=16082")
                print(r.text)
                search_string = "value"
                start_index = r.text.index(search_string)+7
                length=5
                Aussentemperatur = r.text[start_index:start_index+length]
                print(Aussentemperatur)
                text = 'A-Temperatur %5.1f\xDFC' % float(Aussentemperatur)
                lcd.write_line(0, 0, text)                
                
                
                # Luftfeuchte Aussen Fernsehzimmer
                r= requests.get("http://192.168.178.113/config/xmlapi/state.cgi?sid=hwvVLiMcFhWOZNVO&datapoint_id=16081")                
                print(r.text)
                search_string = "value"
                start_index = r.text.index(search_string)+7
                length=2
                A_Luftfeuchte = r.text[start_index:start_index+length]
                print(A_Luftfeuchte)
                text = 'A-Luftfeuchte  %4.0f%%' % float(A_Luftfeuchte)
                lcd.write_line(1, 0, text)
                
                # Innentemperatur Fernsehzimmer
                
                r = requests.get("http://192.168.178.113/config/xmlapi/state.cgi?sid=hwvVLiMcFhWOZNVO&datapoint_id=13576")
                print(r.text)
                search_string = "value"
                start_index = r.text.index(search_string)+7
                length=5
                Innentemperatur = r.text[start_index:start_index+length]
                print(Innentemperatur)
                text = 'I-Temperatur %5.1f\xDFC' % float(Innentemperatur)
                lcd.write_line(2, 0, text)                
                
                
                # Luftfeuchte Innen Fernsehzimmer
                r= requests.get("http://192.168.178.113/config/xmlapi/state.cgi?sid=hwvVLiMcFhWOZNVO&datapoint_id=13575")                
                print(r.text)
                search_string = "value"
                start_index = r.text.index(search_string)+7
                length=2
                I_Luftfeuchte = r.text[start_index:start_index+length]
                print(I_Luftfeuchte)
                text = 'I-Luftfeuchte  %4.0f%%' % float(I_Luftfeuchte)
                lcd.write_line(3, 0, text)                
                
                time.sleep(15)                
                
                
                
                
            if ansicht ==3:
                print(ansicht)
                text = '                    '
                lcd.write_line(0, 0, text)
                lcd.write_line(1, 0, text)               
                lcd.write_line(2, 0, text)                
                lcd.write_line(3, 0, text)                
                # Helligkeit innen
                
                BrickletAmbientLightV2UID = "yCc" # UID aus dem Brick Viewer für das AmbientLight2
                # Verbindung herstellen
                # ipcon = IPConnection()
                tempBricklet = BrickletAmbientLightV2(BrickletAmbientLightV2UID, ipcon)
                # ipcon.connect(HOST, PORT)
                # Das Hauptprogramm
                Helligkeit = tempBricklet.get_illuminance()/10
                print("aktuelle Helligkeit " + str(Helligkeit) + " lm")
                text = 'Helligkeit   %5.0flm' % float(Helligkeit)
                lcd.write_line(0, 0, text)
                
                # Temperatur Prozessor
                
                tempBricklet = BrickletBarometer(BrickletBarometerUID, ipcon)
                temperature = tempBricklet.get_chip_temperature()
                text = 'T-Chip       %5.1f\xDFC' % (temperature/100.0)
                lcd.write_line(1, 0, text)


                # PVStrom
                
                r = requests.get("http://192.168.178.113/config/xmlapi/state.cgi?sid=hwvVLiMcFhWOZNVO&datapoint_id=36065")                
                print(r.text)
                search_string = "value"
                start_index = r.text.index(search_string)+7
                length=5
                PVStrom = r.text[start_index:start_index+length]
                print(PVStrom)
                text = 'PV-Strom     %5.1fmA' % float(PVStrom)
                lcd.write_line(2, 0, text)
                
                # PV Spannung
                
                r = requests.get("http://192.168.178.113/config/xmlapi/state.cgi?sid=hwvVLiMcFhWOZNVO&datapoint_id=36073")                
                print(r.text)
                search_string = "value"
                start_index = r.text.index(search_string)+7
                length=5
                PVSpannung = r.text[start_index:start_index+length]
                print(PVSpannung)
                text = 'PV-Spannung   %5.1fV' % float(PVSpannung)
                lcd.write_line(3, 0, text)
                time.sleep(5)
                                    
            if ansicht ==4:
                print(ansicht)
                locale.setlocale(locale.LC_TIME, 'de_DE.utf8')
                jetzt =datetime.now()
                # print(jetzt.strftime('%A, %d, %B, %Y, %H:%M:%S'))
                text = '                    '
                lcd.write_line(0, 0, text)
                lcd.write_line(1, 0, text)               
                lcd.write_line(2, 0, text)                
                lcd.write_line(3, 0, text)               
                
                text = ' ' + jetzt.strftime('%A') 
                lcd.write_line(0, 0, text)
                text = ' ' + jetzt.strftime('%d, %B, %Y') 
                lcd.write_line(1, 0, text)
                text = ' ' + jetzt.strftime('%H:%M:%S') 
                lcd.write_line(2, 0, text)
                time.sleep(5)                           
            ansicht = ansicht + 1  
            time.sleep(5)
            # nach 5 Sekunden wird die Schleife wiederholt und um 1 erhöht  
    

input("Press key to exit\n") 
ipcon.disconnect()


