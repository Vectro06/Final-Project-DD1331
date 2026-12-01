# Specifikation

## Inledning

Projektet är ett enkelt spel som utgår från några få regler för att bestämma spridningen av ett så kallat
"matematiskt liv". Programmet ska köras i terminalen och användaren ska först kunna bestämma på vilka positioner
som levande celler befinner sig och sedan hur många generationer som ska gå för varje bild av populationen som visas.

En av de större utmnaningarna är att ta fram en effektiv metod för att kolla igenom hur många grannar varje
cell har utan att behöva göra 8 * bredden * höjden kontroller, alltså kolla alla grannar till alla celler i hela rutnätet.

Den här lösningen innehåller inte det grafiska användargränssnittet i  kodskelettet eller minnet.

## Användarscenarier

### Terminalgränssnittet
Kalle använder sig av programmets terminalgränssnitt. Det första han ser är en tom yta som består av rutnätet av döda celler.
Programmet ber honom ange koordinater för vilka celler som istället ska vara levande. Detta görs kontinuerligt tills han är
nöjd och skriver "klar". Om han råkar skriva utanför rutnätet så anger programmet det maximala värdet i vardera riktning och säger
att han angett otillåtna koordinater. Sedan väljer han hur många generationer som ska visas för varje utskrift och kan sedan se dessa
utskrifter genom att trycka på enter. Han avslutar programmet genom att skriva något istället för att bara trycka på enter.

### GUI
Hanna väljer istället att använda sig av det grafiska användargränssnittet. Detta startar upp pygame som visar henne rutnätet av döda
celler i form av gråa kvadrater. Hon ser även två knappar, en för att tömma rutnätet och en för att stega fram till nästa utskrift. 
Hon kan även skriva in antalet generationer som ska gå mellan varje utskrift/uppdatering av rutnätet som hon kan se. Hon kan även
trycka på en ruta för att ändra dess status för att enklare kunna experimentera med olika startvillkor. Programmet körs tills
hon stänger av det.

## Kodskelett

```
class GameLogic:
  def __init__(self)
    """Här skapas några grundläggande delar av själva rutnätet och det som ska användas för spelets logik.
    Logiken ska använda sig av mängd av levande celler, eftersom en cell endast kan ha två tillstånd."""

  def read_file(self, path)
    """Används för att läsa in levande celler från en textfil på formatet x:y i varje rad."""

  def check_neighbours(self):
    """Här avgörs vilka celler som ska vara levande respektive döda i kommande generation. Detta görs genom
    att lägga till alla grannar till cellerna i mängden av levande celler i en cells_to_check mängd. Detta
    undvikar alltså att kolla överallt där vi vet att levande celler inte finns (Vi vet ju att nya celler endast
    kan uppkomma som grannar till levande celler)."""

  def toggle_cell(self, x, y)
    """Används för att ändra en cell från levande till död genom att lägga till eller ta bort den från mängden av levande celler."""

class TerminalUI:
  def __init__(self, tilemap):
    """Konstrueras om terminalen ska användas som UI. Här läses tilemapen in och eventuellt en fil som ger positioner för levande celler."""

  def draw(self)
    """Ritar ut rutnätet med ASCII grafik där en tom cell är ett "-" och en levande cell "*". Viktigt är att
    den börjar med att stega igenom y-värdena eftersom terminalen printar ut rad för rad."""

 def choose_cells(self):
  """Avnändaren väljer ut vilka celler som ska vara levande respektive döda genom att skriva in x:y för
    för en cell som de vill använda self.tilemap.toggle_cell() på."""

  def run(self)
    """Kör programmet med en while-loop som väntar på att en input ska få en tom sträng "" d.v.s. när
    användaren bara trycker enter och ritar sedan nästa utskrift efter ha steget igenom x antal generationer."""

def main():
  """Kollar om användaren vill använda terminalen eller pygame (GUI), vilket kommer senare."""
```

## Minnet

Programmet skapar ett objekt av typen TerminalUI som innehåller ett objekt av typen Gamelogic som innehåller en mängd (set) av levande 
celler. Den här mängden av levande celler består av tupler av koordinater (int, int). Den har också ett antal metoder för att kunna uppdatera 
den här mängden av levande celler. Den kommer även skapa några temporära objekt, såsom en mängd av platser att undersöka när en ny generation bildas. 

