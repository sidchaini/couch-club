"""Editable prompt banks. The first answer in a quiz row is correct."""
from pathlib import Path
import random


def rows(data):
    return [line.split('|') for line in data.strip().splitlines() if line.strip()]


FRIENDS = rows(Path(__file__).with_name('friends.txt').read_text(encoding='utf-8'))

QUIZ = {
    'World': rows("""
Which city sits on two continents?|Istanbul|Cairo|Lisbon|Athens
Which country has a non-rectangular national flag?|Nepal|Bhutan|Switzerland|Japan
Which sea separates Italy from Croatia?|Adriatic|Baltic|Caspian|Black
Where would you pay in baht?|Thailand|Vietnam|Laos|Malaysia
Which city hosts the Prado Museum?|Madrid|Barcelona|Rome|Paris
Which letter never appears in a US state name?|Q|Z|X|J
Which of these is a landlocked country?|Bolivia|Uruguay|Ecuador|Peru
Which country surrounds Lesotho?|South Africa|Kenya|Botswana|Zimbabwe
What connects the Red Sea to the Mediterranean?|Suez Canal|Panama Canal|Strait of Hormuz|Bosporus
Which river flows through Budapest?|Danube|Thames|Seine|Rhine
In which Indian state is Hampi?|Karnataka|Kerala|Gujarat|Tamil Nadu
Which country is home to the Atacama’s core?|Chile|Australia|Namibia|Mongolia
Which script is read from right to left?|Arabic|Devanagari|Greek|Bengali
Where are the Galápagos Islands?|Ecuador|Brazil|Indonesia|Costa Rica
Which capital is farthest south?|Wellington|Canberra|Buenos Aires|Santiago
Which city was once called Edo?|Tokyo|Seoul|Kyoto|Osaka
Which of these touches the equator?|Kenya|India|South Africa|Mexico
Which fruit is dried to make a prune?|Plum|Pear|Peach|Apricot
Which two spices come from the same fruit?|Nutmeg and mace|Ginger and cinnamon|Cumin and fennel|Clove and pepper
Which of these is a brass instrument?|Trombone|Bassoon|Saxophone|Oboe
"""),
    'Music': rows("""
Which band released the album Rumours?|Fleetwood Mac|ABBA|The Police|Queen
What does a capo do on a guitar?|Raises pitch|Adds reverb|Mutes the strings|Changes volume
Which instrument has 88 keys in its standard modern concert form?|Piano|Accordion|Harpsichord|Harmonium
Who composed the score for the film Lagaan?|A. R. Rahman|Pritam|R. D. Burman|Vishal Bhardwaj
Which family does the sitar belong to?|Strings|Brass|Woodwinds|Percussion
Which act came from Liverpool?|The Beatles|Nirvana|U2|ABBA
What is a group of three performers called?|Trio|Triplet|Triad|Third
Who released the album Lemonade?|Beyoncé|Rihanna|Adele|SZA
What does a crescendo ask you to do?|Get louder|Get softer|Speed up|Stop
Which city is associated with the birth of jazz?|New Orleans|London|Nashville|Seattle
Which instrument uses a double reed?|Oboe|Clarinet|Flute|Trumpet
Which singer was born Farrokh Bulsara?|Freddie Mercury|Elton John|David Bowie|Prince
How many semitones are in a standard octave?|12|7|8|10
Which classical composer wrote The Four Seasons?|Vivaldi|Bach|Chopin|Mozart
Which group released Random Access Memories?|Daft Punk|Radiohead|Coldplay|The Strokes
Who is particularly associated with the tabla?|Zakir Hussain|Ravi Shankar|Hariprasad Chaurasia|Yo-Yo Ma
Which genre originated in Jamaica?|Reggae|Tango|Fado|Flamenco
Who recorded the album 21?|Adele|Taylor Swift|Lorde|Billie Eilish
Which name belongs to a woodwind despite its metal body?|Saxophone|Tuba|Cornet|French horn
What does a metronome mark?|Tempo|Key|Volume|Pitch
"""),
    'Physics & space': rows("""
A star is 5 magnitudes fainter. Its flux is…|1/100|1/5|1/25|1/10
A galaxy has z = 2. Where does a 400 nm line land?|1200 nm|800 nm|200 nm|600 nm
Double the aperture diameter. At fixed wavelength the diffraction limit becomes…|Half the angle|Twice the angle|The same angle|A quarter of the angle
A star has a parallax of 25 milliarcseconds. How far away is it?|40 pc|25 pc|4 pc|250 pc
At fixed radius, double a blackbody’s temperature. Its luminosity increases by…|16×|2×|4×|8×
In the shot-noise limit, how much exposure gives twice the S/N?|4×|2×|8×|√2×
A circular orbit grows to 4× its radius at fixed central mass. The period becomes…|8×|4×|16×|2×
Which has zero electric charge?|Neutron|Positron|Proton|Muon
At fixed speed of light, doubling frequency does what to photon energy?|Doubles it|Halves it|Quadruples it|Nothing
Which quantity has units of angular momentum?|Planck’s constant|Boltzmann’s constant|Magnetic flux|Power
A pendulum’s length quadruples. Its small-angle period…|Doubles|Halves|Quadruples|Stays fixed
A solid sphere rolls without slipping. What fraction of its kinetic energy is rotational?|2/7|2/5|1/2|5/7
What sets a black hole’s Schwarzschild radius?|Mass|Age|Distance from us|Accretion rate
A particle travels at 0.6c. What is its Lorentz factor?|1.25|1.6|1.2|2
How does radiation pressure scale with temperature in a blackbody cavity?|T⁴|T²|T|T³
Which planet has a sidereal rotation period longer than its year?|Venus|Mars|Earth|Jupiter
For a Gaussian, about how much falls within ±2σ of the mean?|95%|68%|90%|99.7%
Which is the SI unit of magnetic flux?|Weber|Tesla|Henry|Farad
In a flat matter-only universe, how does scale factor grow with time?|t^(2/3)|t^(1/2)|t²|exp(t)
How many Lagrange points are in the circular restricted three-body problem?|5|2|3|6
"""),
    'Mental math': [],
}


def math_quiz():
    a,b,c = random.randint(12, 39), random.randint(6, 18), random.randint(2, 9)
    q, answer = random.choice([
        (f'{a} × {b} − {c} = ?', a*b-c),
        (f'{a}² − {a-1}² = ?', 2*a-1),
        (f'What is {b}% of {a*100}?', a*b),
        (f'{a*c} ÷ {c} + {b}² = ?', a+b*b),
        (f'If {c}x + {a} = {c*b+a}, what is x?', b),
        (f'How many distinct pairs can you choose from {a} people?', a*(a-1)//2),
        (f'{a} × {b} + {c} × {a} = ?', a*(b+c)),
    ])
    offsets = random.sample([-10,-2,-1,1,2,5,10,20], 3)
    return [q, str(answer), *(str(answer+n) for n in offsets)]


# Prompt, numeric target, unit, reveal note
SCALES = [
    ('How many seconds are in a non-leap year?',31536000,'seconds','365 × 24 × 60 × 60'),
    ('How many Earth diameters fit across the Sun?',109,'Earths','Roughly 1.39 million km across versus 12,742 km.'),
    ('How long does light take to cross one astronomical unit, in seconds?',499,'seconds','From the Sun to Earth in about 8 minutes and 19 seconds.'),
    ('In a room of 100, each pair shakes hands once. How many handshakes?',4950,'handshakes','100 × 99, divided by 2 so nobody shakes twice.'),
    ('How many millimetres tall is a stack of 10,000 sheets, each 0.1 mm thick?',1000,'mm','One metre of paper.'),
    ('How many kilometres per hour is a satellite doing at 7.8 km/s?',28080,'km/h','Multiply by 3,600 seconds per hour.'),
    ('About how many kilometres around is Earth at the equator?',40075,'km','A quarter turn is about 10,000 km.'),
    ('How many minutes are in a fortnight?',20160,'minutes','14 days × 1,440 minutes.'),
    ('How many different ways can ten people stand in a line?',3628800,'lineups','10 factorial.'),
    ('How many possible results are there for 20 ordered coin flips?',1048576,'sequences','Two choices multiplied together twenty times.'),
    ('How many months would it take to spend a million at 250 a day? Use 30-day months.',133.33,'months','That’s about eleven years.'),
    ('About how many kilometres away is the Moon on average?',384400,'km','Light takes about 1.28 seconds each way.'),
    ('How many pixels make up one 3840 × 2160 frame?',8294400,'pixels','Four times the pixels of 1080p.'),
    ('What is the volume in litres of a 50 × 25 × 2 metre pool?',2500000,'litres','Each cubic metre holds 1,000 litres.'),
    ('How many squares of all sizes are on an 8 × 8 chessboard?',204,'squares','Add 1² + 2² + … + 8².'),
    ('How many times does a heart beating 72 times a minute beat in a day?',103680,'beats','72 × 60 × 24.'),
    ('About how many kilometres does light travel in one millisecond?',300,'km','A thousandth of 299,792 km.'),
    ('How many keys are on 23 standard 88-key pianos?',2024,'keys','An orchestra with a serious storage problem.'),
    ('How many hours would a nonstop 900 km/h flight to the Moon take? Use 384,400 km.',427.11,'hours','Almost 18 days. Bring snacks.'),
    ('How many distinct three-topping pizzas can you make from 15 toppings, no repeats?',455,'pizzas','15 × 14 × 13 divided by 3 factorial.'),
    ('At 24 frames a second, how many frames make up a two-hour film?',172800,'frames','24 × 7,200 seconds.'),
    ('How many minutes would it take to count to a million at two numbers per second?',8333.33,'minutes','Nearly six days without a break.'),
    ('How many dots are on a dozen standard six-sided dice?',252,'dots','Each die has 21 dots.'),
    ('How many metres per second is 100 km/h?',27.78,'m/s','Divide by 3.6.'),
]

# Blank, correct fill, house bluffs, Ig Nobel award year. Award archive https://improbable.com/ig/winners/
PAPERS = [
    ('A Swedish crash-test dummy was built in the shape of a _____.','moose',['polar bear','wild boar','swan'],2022),
    ('Engineers built tiny mechanical grippers using dead _____.','spiders',['mosquitoes','crabs','beetles'],2023),
    ('A fluid mechanics paper explored whether _____ can behave like liquids.','cats',['ants','toddlers','marshmallows'],2017),
    ('An experiment tested whether handling a live _____ changed how people gambled.','crocodile',['snake','lobster','tarantula'],2017),
    ('Scientists tested whether _____ might soften a punch to the jaw.','beards',['mouthwash','chewing gum','dimples'],2021),
    ('A design study tracked finger movements while people turned _____.','knobs',['pages','steering wheels','pancakes'],2022),
    ('In one study, researchers counted and compared hairs in the two _____.','nostrils',['eyebrows','ears','armpits'],2023),
    ('Scientists used chromatography to sort drunk _____ from sober ones.','worms',['fruit flies','ants','shrimp'],2024),
    ('A geology essay took seriously the practice of licking _____.','rocks',['fossils of fish','compasses','tree bark'],2023),
    ('An experiment explored changes in taste by running electricity through _____.','chopsticks',['napkins','dining chairs','oven mitts'],2023),
    ('To study how well a group rides a wave, researchers looked at baby _____.','ducks',['otters','seals','turtles'],2022),
    ('A study sampled the air in _____ to see if chemistry could help with age ratings.','movie theaters',['amusement parks','arcades','comedy clubs'],2021),
    ('A study of paired heart rates looked at people who felt a spark on _____.','blind dates',['roller coasters','dance floors','ski lifts'],2022),
    ('A research team went looking for what more than 350,000 _____ would reveal about bias.','coin flips',['job interviews','penalty kicks','dice rolls'],2024),
    ('Researchers studied whether _____ could help dislodge kidney stones in a model kidney.','roller coasters',['leaf blowers','electric guitars','trampolines'],2018),
    ('Researchers studied how well human _____ cleaned dirty surfaces.','saliva',['hair','earwax','tears'],2018),
]

WORDS = """
espresso machine|space telescope|wedding toast|black hole|parking ticket|speed dating|karaoke|passport|sourdough|sunscreen|milkshake|suitcase|pani puri|wedding photographer|house party|ceiling fan|samosa|midnight snack|traffic jam|beard|ghost story|coconut|elevator|eclipse|rainbow|astronaut|paper cut|wifi password|meteor shower|microscope|taxi driver|croissant|elevator music|roller coaster|fireworks|bumblebee|tornado|passport photo|umbrella|roller skates|sunburn|dinosaur|stargazing|detective|mango lassi|masala chai|rubber duck|treadmill|telescope|bubble wrap|group chat|fridge magnet|campfire|hot air balloon|birthday cake|roller rink|chopsticks|snowman|cheesecake|sunglasses|car wash|shoelace|shampoo|kangaroo|ice cream truck|pillow fight|flute|jigsaw puzzle|teleprompter|backpack|candle|scarecrow|pineapple|guitar solo|late checkout|earphones|hourglass|paper airplane|glitter|pickle|drumroll|sneeze|hedgehog|brain freeze|hammock|beach ball|crossword|speed bump|toothbrush|popcorn|zebra crossing|microwave|cliffhanger|midlife crisis|voice note|skyscraper|museum|rubber band|moonwalk|selfie stick|weather forecast|shopping cart|karaoke duet|spaghetti|skateboard|helmet|board game|fire extinguisher|bowling alley|dog walker|dance battle|thunderstorm|hiking boots|strawberry|sandcastle|water slide|bathtub|piano lesson|golf cart|penguin|eyebrow|sprinkler|panic button|lab coat|lasagna|curtain call|jet lag|light switch|remote control|balloon animal|butterfly|pancake|teabag|sleepwalking|seat belt|kitchen sink|bookshelf|fortune cookie|screen time|camping tent|paper clip|night train|sleeping bag|bungee jump|wristwatch|vending machine|shower cap|cricket bat|electric car|runway|starfish|moustache|snow globe|octopus|bucket list|spider web|alarm clock|palm tree|comic book|chandelier|corkscrew|mirror selfie|footprint|lighthouse|jellyfish|hula hoop|soap opera|solar panel|zip line|puppet show|pizza delivery|laundry basket|espresso shot|coin toss|lightning bolt|air guitar|sandwich|library card|grocery list|red carpet
""".strip().split('|')
