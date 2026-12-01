from pathlib import Path
import pygame
from os import system
from sys import exit

CELL_SIZE = 40

class GameLogic:
    """Innehåller metoderna kopplade till de levande cellerna och separerar logiken från output genom att göra alla beräkningar
    av grannar och uppdatering av positioner för levande celler."""
    def __init__(self):
        """Här skapas några grundläggande delar av själva rutnätet och det som ska användas för spelets logik.
        Logiken ska använda sig av mängd av levande celler, eftersom en cell endast kan ha två tillstånd."""
        self.crossing = True
        self.alive_cells = set()
        self.offsets = [(-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1)]

    def read_file(self, path):
        """Används för att läsa in levande celler från en textfil på formatet x:y i varje rad. Tar in path till denna fil."""
        try:
            with open(path, "r") as handle:
                for line in handle.read().strip().split("\n"):
                    if ":" in line:
                        try:
                            x, y = map(int, line.split(":"))
                            if (0 <= x <= WIDTH - 1) and (0 <= y <= HEIGHT - 1):
                                self.toggle_cell(x, y)
                            else:
                                print("Någon eller några av koordinaterna är utanför rutnätet.")
                                exit()
                        except ValueError:
                            print(f"Någon eller några av koordinaterna i filen {path} är ogiltiga.")
                            exit()
        except IsADirectoryError:
            print("Filen kunde inte läsas in. Är du säker på att den existerar och att du har stavat namnet rätt?")
            exit()

    def get_valid_input(self, prompt, convert_function, validate_function, error_message):
        """Tar input, försöker omvandla den med convert_func, testar mot validate_func,
        och upprepar tills användaren matar in något giltigt."""
        while True:
            try:
                value = convert_function(input(prompt))
                if validate_function(value):
                    return value
                else:
                    print(error_message)
            except ValueError:
                print(error_message)
    
    def get_dimensions(self):
        """Frågar användaren om höjd och bredd av rutnätet genom get_valid_input och returnerar width, height som integers."""
        min_width, max_width, min_height, max_height = 5, 47, 5, 22
        width = self.get_valid_input(
            prompt=f"Ange bredd för rutnätet ({min_width}-{max_width}): ",
            convert_function=int,
            validate_function=lambda w: min_width <= w <= max_width,
            error_message=f"Du måste ange ett heltal mellan {min_width} och {max_width}."
        )
        
        height = self.get_valid_input(
            prompt=f"Ange höjd ({min_height}-{max_height}): ",
            convert_function=int,
            validate_function=lambda h: min_height <= h <= max_height,
            error_message=f"Du måste ange ett heltal mellan {min_height} och {max_height}."
        )
        return width, height
        
    def count_neighbours(self, x, y, modulo_num_width, modulo_num_height):
        """Summerar antalet grannar till den givna cellen och använder modulo för att antingen låta cellen vandra från en sida
        till den andra eller låta den dö vid kanten genom att använda någon modulo större än WIDTH och HEIGHT, t.ex. WIDTH + 3.
        Returnerar en int av alla grannar."""
        neighbours = sum(
                    ((x + offset_x) % modulo_num_width, (y + offset_y) % modulo_num_height) in self.alive_cells
                    for offset_x, offset_y in self.offsets
                )
        return neighbours
    
    def neighbour_positions(self, x, y):
        """Använder self.offsets för att kolla hitta grannarnas positioner. Använder yield för att returnera grannarnas position en i taget, beroende på beteendet av rutnätet alltså
        om game.crossing == True."""
        for offset_x, offset_y in self.offsets + [(0, 0)]:
            new_x, new_y = x + offset_x, y + offset_y
            if self.crossing:
                yield new_x % WIDTH, new_y % HEIGHT
            else:
                if 0 <= new_x < WIDTH and 0 <= new_y < HEIGHT:
                    yield new_x, new_y

    def check_neighbours(self):
        """Här avgörs vilka celler som ska vara levande respektive döda i kommande generation. Detta görs genom
        att lägga till alla grannar till cellerna i mängden av levande celler i en cells_to_check mängd. Detta
        undvikar alltså att kolla överallt där vi vet att levande celler inte finns (Vi vet ju att nya celler endast
        kan uppkomma som grannar till levande celler)."""
        
        new_alive = set()
        cells_to_check = set()
        
        for (x, y) in self.alive_cells:
            for pos in self.neighbour_positions(x, y):
                cells_to_check.add(pos)

        for (x, y) in cells_to_check:
            neighbours = self.count_neighbours(x, y, WIDTH + 3, HEIGHT + 3) if not self.crossing else self.count_neighbours(x, y, WIDTH, HEIGHT)

            alive_now = (x, y) in self.alive_cells
            alive_next = (neighbours == 3 or (alive_now and neighbours == 2))
            if alive_next:
                new_alive.add((x, y))

        self.alive_cells = new_alive

    def toggle_cell(self, x, y):
        """Används för att ändra en cell från levande till död genom att lägga till eller ta bort den från mängden av levande celler."""
        if (x, y) in self.alive_cells:
            self.alive_cells.remove((x, y))
        else:
            self.alive_cells.add((x, y))
    
    def advance(self, generations):
        """Avancerar det antal generationer som getts som parameter."""
        for i in range(generations):
            self.check_neighbours()
        
class TerminalUI:
    """Innehåller alla metoder som behövs då spelet ska köras i terminalen."""
    def __init__(self, game):
        """Konstrueras om terminalen ska användas som UI. Här läses den redan skata instansen av GameLogic in."""
        self.game = game
        
    def draw(self):
        """Ritar ut rutnätet med ASCII grafik där en tom cell är ett "-" och en levande cell "*". Viktigt är att
        den börjar med att stega igenom y-värdena eftersom terminalen printar ut rad för rad."""
        system("clear||cls")
        for y in range(HEIGHT):
            for x in range(WIDTH):
                print("* " if (x, y) in self.game.alive_cells else "- ", end="")
            print("")
        print("# " * WIDTH)

    def choose_cells(self):
        """Avnändaren väljer ut vilka celler som ska vara levande respektive döda genom att skriva in x:y för
        för en cell som de vill använda self.game.toggle_cell() på."""
        choosing = True
        self.draw()
        while choosing:
            choice = input("Skriv var du vill sätta in en cell (x:y) eller 'klar': ")
            if choice.lower() == "klar":
                return
            if ":" in choice:
                try:
                    x, y = map(int, choice.split(":"))
                    if (0 <= x <= WIDTH - 1) and (0 <= y <= HEIGHT - 1):
                        self.game.toggle_cell(x, y)
                        self.draw()
                    else:
                        print(f"Ogiltig input. Välj något x och y sådant att 0 <= x <= {WIDTH - 1} och 0 <= y <= {HEIGHT - 1}")
                except ValueError:
                    print(f"Du måste ange två heltal 0 <= x <= {WIDTH - 1} och 0 <= y <= {HEIGHT - 1}")
            else:
                print("Ogiltig input. Tänk på att använda rätt format med x:y, t.ex. 3:4")
    
    def get_generations(self):
        """Frågar använder om antalet generationer genom att utnyttja get_valid_input"""
        min_generations, max_generations = 1, 99
        return self.game.get_valid_input(
            prompt="Hur många generationer vill du avancera per utskrift? ",
            convert_function=int,
            validate_function=lambda n: min_generations <= n <= max_generations,
            error_message=f"Du måste ange ett heltal mellan {min_generations} och {max_generations}."
        )

    def run(self):
        """Kör programmet med en while-loop som väntar på att en input ska få en tom sträng "" d.v.s. när
        användaren bara trycker enter och ritar sedan nästa utskrift efter ha steget igenom x antal generationer."""
        self.choose_cells()
        
        generations = self.get_generations()
        self.draw()
        print(f"Tryck ENTER för att avancera {generations} generation/er och ange vad som helst för att avsluta programmet.")
        while True:
            val = input("")
            if val == "":
                self.game.advance(generations)
                self.draw()
            else:
                break

class PygameUI:
    """Innehåller metoderna för att rita upp ett GUI för användaren att interagera med."""
    def __init__(self, game):
        """Tar in GameLogic objektet som skapats och innehåller information om storleken på cellerna, knapparna och textrutan.
        Initialiserar även pygame."""
        self.GREY1, self.GREY2, self.YELLOW, self.WHITE, self.BLACK, self.BG_COLOUR, self.TEXT_SQUARE_COLOUR = "#5e5a5a", "#4d4545", "#ebfc00fd", (255, 255, 255), (0, 0, 0), (128, 128, 128), (120, 120, 120)
        
        self.game = game
        self.text_input = "1"
        self.generations = int(self.text_input)

        self.button_width, self.button_height, self.text_field_width, self.padding, self.padding_y = 100, 50, 60, 30, 30
        
        total_controls_width = self.button_width * 2 + self.padding * 2 + self.text_field_width
        self.padding_far_left = (WIDTH * CELL_SIZE - total_controls_width) / 2
        self.button_y = HEIGHT * CELL_SIZE + self.padding_y
        
        pygame.init()
        input_text_size, button_text_size = 50, 30
        self.text_font = pygame.font.SysFont("Arial", size=input_text_size, bold=True)
        self.button_font = pygame.font.SysFont("Arial", size=button_text_size, bold=True)
        self.screen = pygame.display.set_mode((WIDTH * CELL_SIZE, HEIGHT * CELL_SIZE + self.button_height + 2 * self.padding_y))
        pygame.display.set_caption("Game Of Life")
        
        self.input_box = pygame.Rect(self.padding_far_left + self.button_width + self.padding, HEIGHT * CELL_SIZE + self.padding_y, self.text_field_width, self.button_height)
        self.BUTTONS_SPECS = [
            ("Empty", self.clear),
            ("Next", self.advance_button)
        ]
        self.buttons = self.create_buttons(self.BUTTONS_SPECS)
        
        self.clock = pygame.time.Clock()
    
    def draw(self):
        """Ritar rutnätet som cellerna befinner sig på med alternarade nyanser av grå så att man får ett slags schackbräde."""
        for y in range(HEIGHT):
            for x in range(WIDTH):
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                if (x, y) in self.game.alive_cells:
                    pygame.draw.rect(self.screen, self.YELLOW, rect)
                else:
                    color = self.GREY1 if (x + y) % 2 == 0 else self.GREY2
                    pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, self.BG_COLOUR, rect, 1)
        
        self.draw_interactive_elements()
    
    def create_buttons(self, button_specs):
        """Skapar knappar baserade på en lista av (text, funktion)-tupler."""
        buttons = []
        for i, (label, function) in enumerate(button_specs):
            rect = pygame.Rect(self.padding_far_left + i * (self.button_width + self.padding * 2 + self.text_field_width), self.button_y, self.button_width, self.button_height)
            buttons.append({"rect": rect, "text": label, "function": function})
        return buttons
    
    def clear(self):
        """Tömmer brädet på levande celler. Behövs för knappen 'Empty'."""
        self.game.alive_cells.clear()
    
    def advance_button(self):
        """Är till för 'Next' knappen som ska avancera ett antal generationer men inte kan ta input."""
        for i in range(int(self.generations)):
            self.game.check_neighbours()
    
    def draw_interactive_elements(self):
        """Ritar båda knapparna och textfältet."""
        for button in self.buttons:
            self.draw_button(button["rect"], button["text"])
        
        pygame.draw.rect(self.screen, self.TEXT_SQUARE_COLOUR, self.input_box)
        number_of_generations = self.text_font.render(self.text_input, False, self.BLACK, self.TEXT_SQUARE_COLOUR)
        self.screen.blit(number_of_generations, (self.padding_far_left + self.button_width + self.padding, self.button_y))
    
    def draw_button(self, rect, text):
        """Tar in en rect som ska ha en viss text på sig och ritar ut denna i fönstret."""
        pygame.draw.rect(self.screen, self.WHITE, rect, border_radius=6)
        label = self.button_font.render(text, True, self.BLACK)
        label_rect = label.get_rect(center=rect.center)
        self.screen.blit(label, label_rect)
    
    def check_input_text(self):
        """Hanterar tom input eller input som är 0 för antalet generationer."""
        if self.text_input == "" or int(self.text_input) == 0:
            self.text_input = "1"
        self.generations = int(self.text_input)
        self.input_active = False
    
    def mouse_events(self, event):
        """Hanterar alla musklick som sker medan programmet körs. Detta inkluderar, ändring av status av cell, hantering av
        när vi vill ta in text input genom textfältet och vad som händer när en knapp trycks."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_x, mouse_y = event.pos
                if mouse_y < CELL_SIZE * HEIGHT:
                    x, y = mouse_x // CELL_SIZE, mouse_y // CELL_SIZE
                    self.game.toggle_cell(x, y)
                
                if self.input_box.collidepoint(event.pos):
                    self.input_active = True
                else:
                    self.check_input_text()

                for button in self.buttons:
                    if button["rect"].collidepoint(event.pos):
                        button["function"]()

    def pygame_events(self):
        """Innehåller event-loopen för programmet som hanterar all interaktion från användaren,
        bland annat från tangentbordet och musen."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if event.type == pygame.KEYDOWN:
                if self.input_active:
                    if event.key == pygame.K_RETURN:
                        self.check_input_text()
                    if event.unicode.isdigit():
                        if len(self.text_input + event.unicode) > 2:
                            pass
                        else:
                            self.text_input += event.unicode
                    if event.key == pygame.K_BACKSPACE:
                        self.text_input = self.text_input[:-1]
                
            self.mouse_events(event)
    
    def run(self):
        """Innehåller loopen som körs 60 gånger per sekund och ritar ut allt som användaren ska se och hanterar även alla events."""
        self.running = True
        self.input_active = False
        
        while self.running:
            self.clock.tick(60)
            self.screen.fill(self.BG_COLOUR)
            
            self.draw()
            self.pygame_events()
            
            pygame.display.flip()
        pygame.quit()

def get_conditions(game):
    """Frågar användaren om hen vill läsa in koordinater från någon fil och om rutnätet ska vara fastklistrat vid sidorna. Bestämer även konstanterna
    WIDTH och HEIGHT."""
    global WIDTH, HEIGHT
    WIDTH, HEIGHT = game.get_dimensions()
    
    path_choice = input("Skriv in namnet på en fil som du vill läsa in koordinater ifrån. Om du inte vill det skriv n ")
    if path_choice.lower() != "n":
        try:
            path = Path(path_choice)
            game.read_file(path)
        except FileNotFoundError:
            print("Filen kunde inte läsas in. Är du säker på att den existerar och att du har stavat namnet rätt?")
            exit()
            
    while True:
        crossing_check = input("Vill du att cellerna ska kunna röra sig från ena sidan av skärmen till andra utan att dö? (y/n) ").lower()
        if crossing_check in ("y", "n"):
            game.crossing = (crossing_check == "y")
            return
        else:
            print("Du måste välja ja eller nej genom att skriva y eller n.")

def main():
    """Kollar om användaren vill använda terminalen eller pygame (GUI) och kör sedan run() metoden för den givna klassen."""
    system("clear||cls")
    print(f"Välkommen till Conways Game of Life! Du får först ange några parametrar som bestämmer hur programmet ska köras.")
    
    game = GameLogic()
    get_conditions(game)
    
    ui_mode = input("Vill du ha ett GUI eller ett terminalgränssnitt (g/t)? ").lower()
    ui = TerminalUI(game) if ui_mode == "t" else PygameUI(game) if ui_mode == "g" else print("Du måste välja mellan GUI eller terminalgränssnittet (g/t).")
    if ui_mode in ("t", "g"):
        ui.run()

if __name__ == "__main__":
    main()