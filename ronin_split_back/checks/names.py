"""What every part is called: the same words in the print list, the exploded view, the parts sheet and the 3D model."""
import json, os
PRINT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'print_parts')
WORDS = [('Crown', 'Crown'), ('Side', 'Side of the front shell'), ('Jaw', 'Jaw with the lower face'), ('Brow', 'Brow'), ('Face_Spacer', 'Spacer between face and side'), ('Pin', 'Pin that lines up a seam'), ('Mount', 'Front mount (decoration)'), ('Pod', 'Side pod (decoration)'), ('Tab', 'Small tab (decoration)'), ('Ribbed_Trim', 'Ribbed trim (decoration)'), ('Plug_Brow', 'Cap for the hole in the brow'), ('Plug_Chin', 'Cap for the hole in the chin'), ('Forehead_Rest', 'Forehead rest (holds foam)'), ('Glasses_Guide', 'Guide for the glasses'), ('Chin_Cradle', 'Chin cradle'), ('Chin_Mount', 'Holder of the chin cradle'), ('Fan_Seat', 'Seat for a fan'), ('Cable_Clip', 'Cable clip'),
    ('Crown_Bracket', 'Bracket in the crown'), ('Side_Bracket', 'Side bracket with click finger'), ('Cap', 'Round cap over the joint'), ('Band', 'Middle band'), ('Side_Band', 'Side band'), ('Rear_Shell', 'Back piece'), ('Back_Bracket', 'Bracket in the back piece'), ('Nape_Shelf', 'Shelf under the back of the skull'), ('Vent', 'Air grille'), ('Vent_Slot', 'Black corner'), ('Knee_Rear', 'Hinge, half in the back piece'), ('Strip', 'Side strip'), ('Knee_Strip', 'Hinge, half in the strip'), ('Lock_Body', 'Lock body, glued into the strip'), ('Lock_Slide', 'Red slide with pull tab'), ('Lock_Cover', 'Lock cover'), ('Button', 'Round button (cap)'), ('Tray', 'Recess plate in the front shell'), ('Stud_Base', 'Wedge base of the stud'), ('Guide', 'Guide for the strip'),
    ('Metal', 'Screws and nuts'), ('Metal_Face_Screws', 'Screws of the face and the pods'), ('Metal_Knee_Rear_Axle', 'Hinge axle, screw M3 x 50'), ('Metal_Stud', 'Steel stud, screw M5 x 20'), ('Metal_Stud_Screws', 'Countersunk screws M3 x 10'), ('Metal_Lock_Spring', 'Spring from a ball pen'), ('Metal_Lock_Screws', 'Lock screws M3 x 6'), ('Metal_Strip_Small', 'Button-head screw M3 x 8'), ('Metal_Crown_Rim', 'Countersunk screws M3 x 8'), ('Metal_Side_Rim', 'Countersunk screw M3 x 10'), ('Metal_Knee_Rear_Screws', 'Screws M3 x 12 with cup washers'), ('Metal_Strip_Screws', 'Screws M3 x 12 with cup washers'), ('Metal_Rear_Screws', 'Screws M3 x 10 with cup washers'), ('Metal_Crown_Axle', 'Joint screw M3 x 25'), ('Metal_Back_Bracket_Axle', 'Joint screw M3 x 25'), ('Metal_Front_Axle', 'Joint screw M3 x 30'), ('Metal_Knee_Rear_Side_Axle', 'Joint screw M3 x 12'),
    ('Soft', 'Foam'), ('Soft_Seal', 'Foam tape'), ('Soft_Seal_Brow', 'Foam cord in the forehead seam'), ('Soft_Strip_Trim', 'Rubber edge trim'), ('Soft_Rear_Trim', 'Rubber edge trim'), ('Soft_Nape', 'Neck roll, foam'), ('Soft_Strip_Pad', 'Padding of the strip, foam')]


def word(k):
    """words for a part, by the longest name that fits"""
    return max((q for q in WORDS if k.startswith(q[0])), key=lambda q: len(q[0]))[1]


def side(k, program=True):
    """the side as the wearer sees it.  Inside the program "Left" is x > 0, and that is the wearer's right; the file names are already the wearer's"""
    left, right = (', right', ', left') if program else (', left', ', right'); return left if k.endswith('_Left') else right if k.endswith('_Right') else ''


def printed():
    """the print list: {name without number: file, count, size, cm3, feet_cm3}, in the order of the numbers"""
    return json.load(open(os.path.join(PRINT, 'parts_index.json')))['parts']
