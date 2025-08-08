from a3_support import *
import tkinter as tk
import PIL
from tkinter import messagebox
from tkinter import filedialog
from PIL import Image, ImageTk
import random

class Entity(object):
    """Creates the class entity that represents the elements in the grid"""

    def display(self) -> str:
        """Returns: (str): The character representing this entity"""
        raise NotImplementedError()

    def __repr__(self) -> str:
        """Returns: (str): Representation of the entity"""
        return '{}()'.format(self.__name__())

    def __name__(self) -> str:
        """"Returns: (str): The name of the class, in this case Entity"""
        name = 'Entity'
        return name

class Player(Entity):
    """Creates the class player, a subclass of entity"""

    def display(self)-> str:
        """(str): The string representation of the entity Player"""
        return PLAYER

    def __name__(self) -> str:
        """"Returns: (str): The name of the class, in this case Player"""
        name = 'Player'
        return name

class Destroyable(Entity):
    """Creates the class destroyable, a subclass of entity"""

    def display(self) -> str:
        """(str): The string representation of the entity destroyable"""
        return DESTROYABLE

    def __name__(self) -> str:
        """"Returns: (str): The name of the class, in this case Destroyable"""
        name = 'Destroyable'
        return name

class Collectable(Entity):
    """Creates the class collectable, a subclass of entity"""

    def display(self)->str:
        """(str): The string representation of the entity collectable"""
        return COLLECTABLE

    def __name__(self) -> str:
        """"Returns: (str): The name of the class, in this case Collectable"""
        name = 'Collectable'
        return name

class Blocker(Entity):
    """Creates the class Blocker, subclass of entity"""

    def display(self)->str:
         """(str): The string representation of the entity Blocker"""
         return BLOCKER

    def __name__(self) -> str:
        """"Returns: (str): The name of the class, in this case Blocker"""
        name = 'Blocker'
        return name

class Grid(object):
    """Creates the object grid, where the game is played on"""

    def __init__(self, size: int)->None:
        """"Creates the instance of grid, and dictionary holding the entities

        Parametres:
            size(int): The amount of rows and columns the grid should have.
        """
        self._size = size
        self._grid_entities = {}

    def get_size(self) -> int:
        """(int): Returns the size of the grid"""
        return self._size

    def add_entity(self, position: Position, entity: Entity) ->None:
        """Adds an entity to the grid depending on the position and the entity

        Parametres:
            position(Position): The position on the grid
            entity(Entity): The enetity to be added to the grid
        """
        if self.in_bounds(position):
            self._grid_entities[position] = entity

    def get_entities(self) -> Dict[Position, Entity]:
        """(Dict[Position, Entity]): returns dictionary with the position and
        entity at that position"""
        return self._grid_entities

    def get_entity(self, position: Position) -> Optional[Entity]:
        """Returns the entity at the given position

        Parametres:
            position(Position): The position, of the entity we want

        Returns:
            (Optional[Entity]): The entity there, or None if no entity is there 
        """
        return self._grid_entities.get(position,None)

    def remove_entity(self, position: Position) -> None:
        """Removes the entity an the given position

        parametres:
            position(Position): The position of the entity you want to remove
        """
        self._grid_entities.pop(position)

    def serialise(self) -> Dict[Tuple[int, int], str]:
        """Converts dictionary of positions and entities into tuples and strings

        Returns:
            (Dict[Tuple[int,int],str]): The simplified and serialised dictionary
        """
        new = {}
        
        for key in self._grid_entities:
            new[(key.get_x(),key.get_y())] = self._grid_entities[key].display()

        return new

    def in_bounds(self, position: Position) -> bool:
        """Returns True iff the position supplied is in bounds

        Parameters:
            position(Position): The position the function wants to check

        Returns:
            (bool): True or False whether the position is out of bounds
        """
        if position.get_x() >= 0 and position.get_x() < self.get_size() and position.get_y() >= 0 and position.get_y() < self.get_size():
            return True
        return False

    def __repr__(self) -> str:
        """Returns: (str)Representation of the grid class"""
        return 'Grid({})'.format(self.get_size())

class Game:
    """Class game that handles the game logic within the grid and entities"""

    def __init__(self, size: int) -> None:
        """Creates a instance of Game and a flag saying if the game is over

        Parameters:
            size(int): The size of the dimensions of the grid
        """
        self._size = size
        self._game_won = None
        self._grid = Grid(self._size)
        self._collected_total = 0
        self._destroyed_total = 0
        self._total_shots = 0
        self._lost = False
        

    def get_grid(self) -> Grid:
        """Returns:(Grid) The grid instance handled by the game"""
        return self._grid

    def get_player_position(self) -> Position:
        """Returns:(Position) The position of the player in the grid instance"""
        for key in self._grid.get_entities():
            entity = self._grid.get_entities()[key]
            if entity.__name__() == 'Player':
                return key

    def get_num_collected(self) -> int:
        """Returns: (int) The number of points collected"""
        return self._collected_total

    def get_num_destroyed(self) -> int:
        """Returns: (int) The number of destroyables destroyed"""
        return self._destroyed_total
        
    def get_total_shots(self) -> int:
        """Returns: (int) The total number of shots fired"""
        return self._total_shots

    def rotate_grid(self, direction: str) -> None:
        """Rotates the entities on the grid based on the direction given

        Parameters:
            direction(str): The direction to rotate the entites
        """
        positions = {}
        for key in self.get_grid().get_entities():
            positions[key] = self.get_grid().get_entities()[key]

        #Moves every entity right by one. Only removes a entity if it's left
        #side does not have an entity.
        if direction == RIGHT:
            for key in positions:

                # If the right side of the entity is out of bounds
                if key.get_x() == self.get_grid().get_size()-1 and positions[key].display() != PLAYER:
                    right_side = Position(0,key.get_y())
                    left_side = Position(key.get_x()-1,key.get_y())
                    self.get_grid().add_entity(right_side, positions.get(key))
                    if left_side not in positions:
                        self.get_grid().remove_entity(key)
                        

                #If the left side of the entity is out of bounds
                elif key.get_x()-1 < 0 and positions[key].display() != PLAYER:
                    right_side = Position(key.get_x()+1,key.get_y())
                    left_side = Position(self.get_grid().get_size()-1,key.get_y())
                    self.get_grid().add_entity(right_side, positions.get(key))
                    if left_side not in positions:
                        self.get_grid().remove_entity(key)

                #If both the right and left side are in bounds
                elif positions[key].display() != PLAYER:
                    right_side = Position(key.get_x()+1,key.get_y())
                    left_side = Position(key.get_x()-1,key.get_y())
                    self.get_grid().add_entity(right_side, positions.get(key))
                    if left_side not in positions:
                        self.get_grid().remove_entity(key)

        # The same as above, but moves every entity left by one. Only removes an
        #entity if it's right side does not have an entity.
        else:
            for key in positions:

                #If the left side of the entity is out of bounds
                if key.get_x() == 0 and positions[key].display() != PLAYER:
                    left_side = Position(self.get_grid().get_size()-1,key.get_y())
                    right_side = Position(key.get_x()+1,key.get_y())
                    self.get_grid().add_entity(left_side, positions.get(key))
                    if right_side not in positions:
                        self.get_grid().remove_entity(key)

                #If the right side of the entity is out of bounds
                elif key.get_x()+1 > self.get_grid().get_size()-1 and positions[key].display() != PLAYER:
                    left_side = Position(key.get_x()-1,key.get_y())
                    right_side = Position(0,key.get_y())
                    self.get_grid().add_entity(left_side, positions.get(key))
                    if right_side not in positions:
                        self.get_grid().remove_entity(key)

                #If both the sides are in bounds
                elif positions[key].display() != PLAYER:
                    right_side = Position(key.get_x()+1,key.get_y())
                    left_side = Position(key.get_x()-1,key.get_y())
                    self.get_grid().add_entity(left_side, positions.get(key))
                    if right_side not in positions:
                        self.get_grid().remove_entity(key)

    def _create_entity(slef, display: str) -> Entity:
        """Creates entity based on the display chracter given

        Parameters:
            display(str): The character of the entity you want created

        Returns:
            (Entity): The entity class based on the display given
        """

        # Returns the entity based on the display given
        if display == PLAYER:
            return Player()
        elif display == COLLECTABLE:
            return Collectable()
        elif display == DESTROYABLE:
            return Destroyable()
        elif display == BLOCKER:
            return Blocker()
        else:
            raise NotImplementedError()

    def generate_entities(self) -> None:
        """
        Method given to the students to generate a random amount of entities to
        add into the game after each step
        """
        # Generate amount
        entity_count = random.randint(0, self.get_grid().get_size() - 3)
        entities = random.choices(ENTITY_TYPES, k=entity_count)

        # Blocker in a 1 in 4 chance
        blocker = random.randint(1, 4) % 4 == 0

        # UNCOMMENT THIS FOR TASK 3 (CSSE7030)
        # bomb = False
        # if not blocker:
        #     bomb = random.randint(1, 4) % 4 == 0

        total_count = entity_count
        if blocker:
            total_count += 1
            entities.append(BLOCKER)

        # UNCOMMENT THIS FOR TASK 3 (CSSE7030)
        # if bomb:
        #     total_count += 1
        #     entities.append(BOMB)

        entity_index = random.sample(range(self.get_grid().get_size()),
                                     total_count)

        # Add entities into grid
        for pos, entity in zip(entity_index, entities):
            position = Position(pos, self.get_grid().get_size() - 1)
            new_entity = self._create_entity(entity)
            self.get_grid().add_entity(position, new_entity)

    def step(self) -> None:
        """Moves all entities on the board up by one"""
        positions = {}
        for key in self.get_grid().get_entities():
            positions[key] = self.get_grid().get_entities()[key]

        # Moves all entities forward. 
        for key in positions:
            if positions[key].display() != PLAYER:
                front = Position(key.get_x(),key.get_y()-1)
                behind = Position(key.get_x(),key.get_y()+1)

                if front.get_y() == 0 and positions[key].display()== DESTROYABLE:
                    self._lost = True

                if front.get_y() != 0 :
                    self.get_grid().add_entity(front, positions.get(key))

                #if front.get_y() == 0:
                    #self.get_grid().remove_entity(key)

                if behind not in positions:
                    self.get_grid().remove_entity(key)
        self.generate_entities()
    def fire(self, shot_type: str) -> None:
        """Handles firing and collectiong shots of the player

        Parameters:
            shot_type(str): The type of shot, collecting or destroying
        """
        # increments shots and moves bullet down grid until it collides with entity
        self._total_shots += 1
        player = self.get_player_position()
        for shot in range(1,self._size):
            point = Position(player.get_x(),shot)
            entity = self.get_grid().get_entity(point)
            
            #If the buller hits a blocker, nothing happens
            if self.get_grid().get_entity(point):
                if entity.__name__() == 'Blocker':
                    break
                
                #If the bullet hits a entity, and the shot was destroy, entity destroyed
                elif entity and shot_type == DESTROY:
                    self.get_grid().remove_entity(point)
                    self._destroyed_total += 1
                    break
                
                #If you fire a collect shot at a destroyable, nothing happens
                elif entity and shot_type == COLLECT and entity.__name__() == 'Destroyable':
                    break
                
                #If collectbale hit by collect shot, It is collected and added to count
                elif entity and shot_type == COLLECT and entity.__name__() == 'Collectable':
                    self.get_grid().remove_entity(point)
                    self._collected_total += 1
                    break

    def has_won(self)-> bool:
        """Returns:(bool):True iff the player has won the game"""
        #If player collects 7 shots, the game is over
        if self._collected_total == 7:
            return True
        return False

    def has_lost(self) -> bool:
        """Returns:(bool) True iff tje player has lost the game"""
        return self._lost

    def reset_shot(self) -> None:
        """resets the shots total, collected and destroyed"""
        self._total_shots = 0
        self._collected_total = 0
        self._destroyed_total = 0

    def get_shots(self) -> list:
        """Returns(list: A list with all the three types of shot counters"""
        shot = [self._total_shots,self._collected_total,self._destroyed_total]
        return shot

    def set_shots(self, total:int, collected:int, destroyed:int)->None:
        """Sets the shot counts to the one's specified

        parameters:
            total(int): The total shots taken
            collected(int) : The amount of collectables collected
            destroyed(int): The amount of entities destroyed
        """
        self._total_shots = total
        self._collected_total = collected
        self._destroyed_total = destroyed

class AbstractField(tk.Canvas):
    """Abstract view class that will be used to create other view classes"""

    def __init__(self, master, rows: int, cols: int, width: int, height: int, **kwargs):
        """Creates an instance of AbstractField

        Parameters:
            master:Master window passed into the function
            rows: The number of rows in grid
            cols: The number of cols in grid
            width: width of the grid
            height: Height of the grid
            **kwargs: any other arguement passed by tk.Canvas
        """
        super().__init__(master, **kwargs)
        self._rows = rows
        self._cols = cols
        self._width = width
        self._height = height

    def get_bbox(self, position: Position) -> tuple:
        """Returns: (Tuple) the bounding box of the entity at that position

        Parameters:
            position(Position): The position on the grid
        """

        # BoundingBox is found by using height and width of grid
        x = self._width//self._cols
        y = self._height//self._rows
        y_min = position.get_y() * y
        y_max = (position.get_y()+1) * y
        x_min = position.get_x() * x
        x_max = (position.get_x()+1) * x
        return (x_min,y_min,x_max,y_max)

    def get_position_center(self, position: Position) ->tuple:
        """Returns the center of the cell at the given position

        parameters:
            position(Position): The position to find the center of

        Returns:
            (pixel): The center of the given position
        """
        x = self._width//self._cols//2
        y = self._height//self._rows//2
        box = self.get_bbox(position)
        return(box[0]+x, box[1]+y)

    def annotate_position(self, position: Position, text: str, canvas, color:str = 'black') -> None:
        """Anotates the center of the cell with provided text

        Parameters:
            position(Position): The position of the cell you want to annotate
            text(str): The text you want to put in the cell
        """
        middle = self.get_position_center(position)
        canvas.create_text(middle[0], middle[1], text =text, fill = color)

class GameField(AbstractField):
    """Creates the class Gamefield which displays the game"""

    def __init__(self, master, size, width, height, **kwargs) -> None:
        """Creates an instance of GameField. Both row and col a created

        Parameters:
            master: The window passed through from AbstractField
            size: The size of the grid
            width: The width of the grid in pixels
            height: The height of the grid in pixels
            **kwargs: Any other arguements that are passed through
        """
        self._master = master
        self._rows = size
        self._cols = size
        self._width = width
        self._height = height

        self._gamefield = tk.Canvas(master, width = width, height = height, bg = FIELD_COLOUR,)
        self._gamefield.pack(side = tk.LEFT)

    def draw_grid(self, entities) -> None:
        """draws the entities in the game grid

        Parameters:
            entities(Entities): The entity to draw
        """
        x = self._width//self._cols
        y = self._height//self._rows
        self._gamefield.delete('all')
        self.draw_player_area()
        #Creates the final grid that is displayed
        for entity in entities:
            box = self.get_bbox(entity)
            self._gamefield.create_rectangle(box[0],box[1],box[2],box[3],fill = COLOURS[entities[entity].display()])
            self.annotate_position(entity, entities[entity].display(),self._gamefield)

    def draw_player_area(self) -> None:
        """Draws the area around the player. This is the top row"""
        x = self._width//self._cols
        y = self._height//self._rows
        y_min = y
        y_max = 0
        x_min = 0
        x_max = self._width
        self._gamefield.create_rectangle(x_min,y_min,x_max,y_max,fill = PLAYER_AREA)
        

    def canvas(self) -> tk.Canvas:
        """Returns the tk.Canvas created in the init function"""
        return self._gamefield

class ScoreBar(AbstractField):
    """Creates the class ScoreBar which shows game score and statistics"""

    def __init__(self, master, rows: int, **kwargs) -> None:
        """Creates an instance of Scorebar

        Parameters:
            master: The window passed through AbstractField
            row: The amount of rows in the ScoreBar
            **kwargs:Any other arguements that are passed through
        """
        self._master = master
        self._rows = rows
        self._cols = 2
        self._width = SCORE_WIDTH
        self._height = MAP_HEIGHT
        #Creation of scoreboard canvas
        self._score_bar = tk.Canvas(master, width = SCORE_WIDTH, height = MAP_HEIGHT, bg = SCORE_COLOUR)
        self._score_bar.pack(side = tk.RIGHT)

        self.draw_scoreboard(0,0)
        
    def draw_scoreboard(self, collected: int, destroyed: int) -> None:
        """clears and then redraws the scoreboard

        collected(int): The amount of collectables collected
        destroyed(int)L The amount of entities destroyed
        """
        # measurements to draw scoreboard 
        x = self._width//self._cols
        y = self._height//self._rows
        self._score_bar.delete('all')

        #creating scoreboard in canvas
        self._score_bar.create_text(x,y//2, text ='Score', fill = 'white', font = ('Arial',20))
        self.annotate_position(Position(0,1),'Collected:',self._score_bar, 'white')
        self.annotate_position(Position(0,2),'Destroyed:',self._score_bar, 'white')
        self.annotate_position(Position(1,1),'{}'.format(collected),self._score_bar, 'white')
        self.annotate_position(Position(1,2),'{}'.format(destroyed),self._score_bar, 'white') 
       
    
class HackerController:
    """Creates the controller, that manages both the view and model"""

    def __init__(self, master, size: int) -> None:
        """Creates the instance HackerController aswell as the canvases and game

        Parameters:
            master = Master window that will display everything
            size = size of the grid
        """
        #create instance variables and load player entity into grid 
        main_frame = tk.Canvas(master)
        label_frame = tk.Frame(main_frame, width = MAP_WIDTH + SCORE_WIDTH, height = 0)
        self._master = master
        self._size = size
        self._game = Game(self._size)
        self._count = 0
        P = Player()
        self._game.get_grid().add_entity(Position(self._size//2,0),P)

        #create hacker title and scoreboard and gamefield canvas
        self._title = tk.Label(master, bg = TITLE_BG, text = TITLE, fg = 'white', font = TITLE_FONT)
        self._title.pack(expand = True, fill = 'x')
        label_frame.pack(side = tk.TOP)
        self._gamefield = GameField(main_frame, self._size, MAP_WIDTH, MAP_HEIGHT)
        self._scorebar = ScoreBar(main_frame, self._size)
        main_frame.pack(side = tk.BOTTOM)

        #draw gamefield with player entity
        self._gamefield.draw_grid(self._game.get_grid().get_entities())

        #bind keys to function
        master.bind('<a>',self.handle_keypress)
        master.bind('<d>', self.handle_keypress)
        master.bind('<Return>', self.handle_keypress)
        master.bind('<space>', self.handle_keypress)

        #start automated step function every 2 seconds
        master.after(2000,self.step)

    def handle_keypress(self, event) -> None:
        """Handles any key presses and takes the appropriate action

        Parameters:
            (event): The event that will be handled by the function
        """
        if event.char == 'a':
            self.handle_rotate(LEFT)

        if event.char == 'd':
            self.handle_rotate(RIGHT)

        if event.char == ' ':
            self.handle_fire(DESTROY)

        # handles keypress enter as well as checking if user won game
        if event.char == '\r':
            self.handle_fire(COLLECT)
            if self._game.has_won():
                self.messagebox('You Win!')
                
    def messagebox(self, text) -> None:
        '''displays messagebox with message depending on if user won or loss

        Parameters: (text)str: Text to display in messagebox
        '''
        tk.messagebox.showinfo('Game over',text)
        self._master.destroy()
            

    def draw(self) ->  None:
        """Draws the grid and scoreboard after any action is taken"""
        self._gamefield.draw_grid(self._game.get_grid().get_entities())
        self._scorebar.draw_scoreboard(self._game.get_num_collected(),self._game.get_num_destroyed()) 

    def handle_rotate(self, direction: str) -> None:
        """Handles the key presses a or d and rotates the grid

        Parameters:
            direction(str): The direction to rotate the grid
        """
        self._game.rotate_grid(direction)
        self.draw()

    def handle_fire(self, shot_type: str) -> None:
        """handles the type of shot then redraws the grid

        Parameters:
            shot_type(str): The type of shot fired
        """
        self._game.fire(shot_type)
        self.draw()

    def step(self) -> None:
        """Called every two seconds, causes entites to move forard and draws grid"""
        self._game.step()
        self.draw()
        self._master.after(2000,self.step)

        #Stops game for displaying loss again if user already lost
        if self._game.has_lost() and self._count == 0 and not self._game.has_won():
            self._count += 1
            self.messagebox('You Lost!')

class ImageGameField(GameField):
    """Advanced gamefield that replaces the entities with images"""

    def __init__(self, master, size:int, width:int, height:int, **kwargs) -> None:
        """Creates the instance ImageGameField both row and col are fro, the size

        Parameters:
            master: The window passed through from AbstractField
            size: The size of the grid
            width: The width of the grid in pixels
            height: The height of the grid in pixels
            **kwargs: Any other arguements that are passed through
        """
        self._master = master
        self._rows = size
        self._cols = size
        self._width = width
        self._height = height
        self._dict = {}

        self._gamefield = tk.Canvas(master, width = width, height = height, bg = FIELD_COLOUR,)
        self._gamefield.pack(side = tk.LEFT)

    def draw_grid(self, entities:dict):
        """draws the entities in the game grid

        Parameters:
            entities(Entities): The entity to draw
        """
        x = self._width//self._cols
        y = self._height//self._rows
        self._gamefield.delete('all')
        self.draw_player_area()

        #displays images of every entity in grid at position
        for count,entity in enumerate(entities):
            middle = self.get_position_center(entity)

            #creating image variable that tkinter can process and show
            pilImage = Image.open('images/{}'.format(IMAGES[entities[entity].display()]))
            pilmage = pilImage.resize((x,y))
            image = ImageTk.PhotoImage(pilImage)

            #draws image on canvas and save image to dict to stop garbage collection
            self._gamefield.create_image(middle[0],middle[1],image = image)
            self._dict[count] = image

class StatusBar(tk.Frame):
    """Creates the class status bar which inherits from tk.Frame
    And shows the time, shots fired and a pause play button""" 

    def __init__(self,master,width: int,game: Game) -> None:
        """Initilise the widgets and subwidgets to display the statusbar"""

        super().__init__(master)
        self._master = master
        self._paused =  False
        self._second = 0
        self._minute = 0
        self._width = width
        x = width//6
        self['width'] = self._width
        self._game = game
        self._total_shot = self._game.get_total_shots()

        #frames to store all statusbar info like shots and timer
        self._shot_frame = tk.Frame(self)
        self._time_frame = tk.Frame(self)
        
        self._shot_counter = tk.Label(self._shot_frame,
                                      text="Total Shots")
        
        self._shot = tk.Label(self._shot_frame,
                              text = '{}'.format(self._total_shot))
        
        self._shot.pack(side = tk.BOTTOM)
        self._shot_counter.pack(side = tk.TOP)

        self._shot_frame.pack(side=tk.LEFT,padx=(x,0), pady=10)

        self._timer = tk.Label(self._time_frame,
                               text='Timer')
        
        self._time = tk.Label(self._time_frame,
                              text = '0m 0s')

        self._timer.pack(side = tk.TOP)
        self._time.pack(side = tk.BOTTOM)
        
        self._time_frame.pack(side = tk.LEFT,padx=(x,0), pady=10)
        
        self._playbutton = tk.Button(self, text='Pause', command=self._play)
        self._playbutton.pack(padx=x, side=tk.RIGHT,pady=10)

    def _play(self)-> None:
        """Pauses and unpauses the game"""
        # if game unpaused, timer moves, otherwise timer does not move
        self._paused = not self._paused
        if not self._paused:
            self._playbutton.config(text = 'Pause')
            self._master.after(1000,self.count)
        else:
            self._playbutton.config(text = 'Play')

    def count(self) -> None:
        """increases time every second game is unpasued"""

        #updates timer. if seconds equal 60, minutes increment by 1
        if not self._paused:
            self._second += 1
            
            if self._second == 60:
                self._second = 0
                self._minute += 1
                
            self._time.config(text = '{}m {}s'.format(self._minute,
                                                        self._second))
            self._master.after(1000,self.count)
        if self._paused:
            self.count

    def shot_update(self, shots:int)-> None:
        """updates the overall shots in the status bar"""
        self._shot.config(text = '{}'.format(shots))

    def is_paused(self) -> bool:
        """"returns true iff the game is paused"""
        return self._paused

    def reset_timer(self) -> None:
        """resets the timer, setting minutes and seconds to 0"""
        self._second = 0
        self._minute = 0
        self._time.config(text = '{}m {}s'.format(self._minute,
                                                        self._second))

    def minutes_on_clock(self)-> int:
        """Returns the amount of minutes on timer"""
        return self._minute

    def seconds_on_clock(self)-> int:
        '''Returns:(int) the self._second variable'''
        return self._second

    def set_timer(self, minute:int, second:int) -> None:
        '''set's the timer to a time dictated by the parameters

        parameters:
            minute(int): The minutes in the timer
            seconds(int): The seconds in the timer
        '''
        self._second = second
        self._minute = minute

    def update_timer(self)->None:
        '''Updates the timer'''
        self._time.config(text = '{}m {}s'.format(self._minute,
                                                        self._second))
            
class AdvancedHackerController(HackerController):
    """Advanced hackerController that runs game with images and statusbar"""

    def __init__(self,master,size) -> None:
        """Creates the instance AdvancedHackerController aswell as the canvases

        Parameters:
            master = Master window that will display everything
            size = size of the grid
        """
        #creates variable instances and loads player into game grid
        self._master = master
        self._size = size
        self._game = Game(self._size)
        self._count = 0
        P = Player()
        self._game.get_grid().add_entity(Position(self._size//2,0),P)

        self.main_frame = tk.Frame(master)

        #creates menubar
        menubar = tk.Menu(self.main_frame)
        filemenu = tk.Menu(menubar)
        filemenu.add_command(label = 'New game', command=self.new_game)
        filemenu.add_command(label = 'Save game', command =self.save_game)
        filemenu.add_command(label = 'Load game', command=self.load_game)
        filemenu.add_command(label = 'Quit', command=self.quit)
        menubar.add_cascade(menu = filemenu, label = "File")
        master.config(menu=menubar)

        #frame that stores header Hacker
        label_frame = tk.Frame(self.main_frame, width = MAP_WIDTH + SCORE_WIDTH, height = 0)
        self._title = tk.Label(master, bg = TITLE_BG, text = TITLE, fg = 'white', font = TITLE_FONT)
        self._title.pack(expand = True, fill = 'x')
        label_frame.pack(side = tk.TOP)

        self._gamefield = ImageGameField(self.main_frame, self._size, MAP_WIDTH, MAP_HEIGHT)
        self._scorebar = ScoreBar(self.main_frame, self._size)

        self._statusbar = StatusBar(master,MAP_WIDTH+SCORE_WIDTH, self._game)
        self._statusbar.pack(side = tk.BOTTOM,fill = 'both')
        self.main_frame.pack(side = tk.TOP)

        self._gamefield.draw_grid(self._game.get_grid().get_entities())

        master.bind('<a>',self.handle_keypress)
        master.bind('<d>', self.handle_keypress)
        master.bind('<Return>', self.handle_keypress)
        master.bind('<space>', self.handle_keypress)

        #stars timer after 1 second and starts step after 2
        self._master.after(1000,self._statusbar.count)
        master.after(2000,self.step)

    def handle_keypress(self, event) -> None:
        """Handles any key presses and takes the appropriate action

        Parameters:
            (event): The event that will be handled by the function
        """
        if not self._statusbar.is_paused():
        
            if event.char == 'a':
                self.handle_rotate(LEFT)

            if event.char == 'd':
                self.handle_rotate(RIGHT)

            if event.char == ' ':
                self.handle_fire(DESTROY)

            if event.char == '\r':
                self.handle_fire(COLLECT)
                if self._game.has_won():
                    self.messagebox('You Win!')

    def draw(self) -> None:
        """Draws the grid, scoreboard and status bar after any action is taken"""
        self._gamefield.draw_grid(self._game.get_grid().get_entities())
        self._scorebar.draw_scoreboard(self._game.get_num_collected(),self._game.get_num_destroyed())
        self._statusbar.shot_update(self._game.get_total_shots())
        self._statusbar.update_timer()

    def step(self) -> None:
        """Handles pausing the game and pushes entites up the board"""
        #Will only move if the game is unpaused
        if self._statusbar.is_paused():
            self._master.after(2000,self.step)
        
        else:
            self._game.step()
            self.draw()
            self._master.after(2000,self.step)

            #Stops loss messagbox if user already won or user already lost
            if self._game.has_lost() and self._count == 0 and not self._game.has_won():
                self._count += 1
                self.messagebox('You Lost!')

    def new_game(self) -> None:
        """starts a new game"""
        #List with dict keys to change length of dict in for loop in next part
        positions = []
        for position in self._game.get_grid().get_entities():
            positions.append(position)

        #Use list to remove keys from dictionary
        for entity in positions:
            if self._game.get_grid().get_entities()[entity].display() != PLAYER:
                self._game.get_grid().remove_entity(entity)

        self._statusbar.reset_timer()
        self._game.reset_shot()
        self.draw()

    def quit(self)-> None:
        """Creates a messagebox, asking if the user wants to quit the game"""
        result = tk.messagebox.askquestion("askquestion", 'Are you sure?')
        if result == 'yes':
            self._master.destroy()

    def save_game(self)-> None:
        """Saves the current game to a file directory chosen by the user"""
        f = tk.filedialog.asksaveasfile()
        for entity in self._game.get_grid().serialise():
            f.write('{}\n'.format(self._game.get_grid().serialise()[entity]))
            f.write('{}\n'.format(entity))
        
        #Purpose of !!! is to indicate end of entities in save file
        f.write('!!!\n')
        f.write('{}\n'.format(self._statusbar.minutes_on_clock()))
        f.write('{}\n'.format(self._statusbar.seconds_on_clock()))
        f.write('{}\n'.format(self._game.get_shots()[0]))
        f.write('{}\n'.format(self._game.get_shots()[1]))
        f.write('{}\n'.format(self._game.get_shots()[2]))
        f.close()

    def load_game(self)->None:
        """loads the game saved in a file"""
        #end_point symbolise part of file where timer and shot stats stored
        self.new_game()
        entity = None
        counter = 0
        end_point = False
        score_time = []
        P = Player()
        C = Collectable()
        D = Destroyable()
        B = Blocker()
        
        f = tk.filedialog.askopenfile(mode='r')
        for count,line in enumerate(f):
            if end_point:
                score_time.append(int(line))

            #Because how file is made in save_game
            #entities are in even numbered lines while position in odd number lines
            elif count%2 == 0:
                entity = line

            elif count%2 == 1:
                if entity == '!!!\n':
                    #Point where stats and timer is stored
                    #changes how rest of file is handled
                    score_time.append(int(line))
                    end_point = True

                elif entity == 'P\n':
                    self._game.get_grid().add_entity(Position(int(line[1]),int(line[-3])),P)

                elif entity == 'B\n':
                    self._game.get_grid().add_entity(Position(int(line[1]),int(line[-3])),B)

                elif entity == 'C\n':
                    self._game.get_grid().add_entity(Position(int(line[1]),int(line[-3])),C)

                elif entity == 'D\n':
                    self._game.get_grid().add_entity(Position(int(line[1]),int(line[-3])),D)

        #sets timer and shot count according to file
        self._statusbar.set_timer(score_time[0],score_time[1])
        self._game.set_shots(score_time[2],score_time[3],score_time[4])
        self.draw()
            
def start_game(root, TASK=TASK):
    controller = HackerController

    if TASK != 1:
        controller = AdvancedHackerController

    app = controller(root, GRID_SIZE)
    return app

def main():
    root = tk.Tk()
    root.title(TITLE)
    app = start_game(root)
    root.mainloop()


if __name__ == '__main__':
    main()
