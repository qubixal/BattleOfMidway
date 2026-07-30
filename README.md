# Battle of Midway

A retro-style top-down aerial combat game inspired by the Battle of Midway (June 4-7, 1942). 
For a school project a long time ago based on the War Aviator/GameFrame sample.

## Controls

| Key | Action |
|-----|--------|
| Arrow Keys | Pilot plane |
| Space | Shoot |
| G | Pull a Gacha from the Gacha Machine |
| Mouse | Navigate menus |

## Features

- **5 levels** with increasing difficulty,
- **VC (Victory Credits)**  as currency system
- **Gacha Machine** in the shop (5 VC per spin, 55% credit / 45% fragment odds)
- **Unlockable Jet skin** (with higher fire rate + speed) and **Battleship skin** via 25 fragments each
- **Boss fights** on levels 3 and 5

## Installation

### From PyPI (when published)

```bash
pip install battle-of-midway
battle-of-midway
```

### From Source

Requires Python 3.8+ and Pygame:

```bash
# Clone the repository
git clone https://github.com/ldpleo/BattleOfMidway.git
cd BattleOfMidway

# Create and activate virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the game
python MainController.py
```

### Development

```bash
# Install in development mode
pip install -e .

# Run the game
python MainController.py
```

## Credits

Based on the original War Aviator/GameFrame sample by [Steven](https://github.com/tuxta).

#### Designs

With a few exceptions, all art assets are made originally. Battleship inspired by USS Midway, Boss inspired by the Hiryu Carrier.
Bullet, explosion spritesheet, and islands are open source.

#### Sounds

Soundtracks from Kevin MacLeod, Ian Aisling, and Capturez.
Royalty-free SFX from Pixabay.

---

&copy; Qubixal Studios (QBS)
