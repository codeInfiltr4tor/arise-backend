from app.database import SessionLocal
import app.models
from app.models.exercise import Exercise

def seed():
    db = SessionLocal()

    # Clear existing to avoid duplicates on re-run
    db.query(Exercise).delete()
    db.commit()

    exercises = [
        # ════════════════ GYM — STRENGTH ════════════════
        Exercise(
            name="Bench Press", category="gym", muscle_groups=["chest","shoulders","triceps"],
            equipment="barbell", difficulty="intermediate", block="strength",
            instructions=["Lie flat, grip just outside shoulder width","Lower bar to nipple line","Drive up explosively"],
            coaching_cues=["Keep shoulder blades pinched","Drive feet into floor"],
            common_mistakes=["Bouncing bar off chest","Flaring elbows too wide"],
            gym_connection=None, default_sets=4, default_reps="6", default_rest_seconds=90, xp_reward=50
        ),
        Exercise(
            name="Squat", category="gym", muscle_groups=["legs","glutes"],
            equipment="barbell", difficulty="intermediate", block="strength",
            instructions=["Bar on traps","Feet shoulder-width","Break parallel","Drive up"],
            coaching_cues=["Brace core before descending","Knees track over toes"],
            common_mistakes=["Knees caving in","Heels lifting off ground"],
            gym_connection=None, default_sets=4, default_reps="6", default_rest_seconds=120, xp_reward=60
        ),
        Exercise(
            name="Deadlift", category="gym", muscle_groups=["back","hamstrings","glutes"],
            equipment="barbell", difficulty="intermediate", block="strength",
            instructions=["Hinge at hips, bar over mid-foot","Drive floor away","Lock hips at top"],
            coaching_cues=["Brace like taking a punch","Lats tight"],
            common_mistakes=["Rounding lower back","Bar drifting away from shins"],
            gym_connection=None, default_sets=4, default_reps="5", default_rest_seconds=120, xp_reward=65
        ),
        Exercise(
            name="Pull-Up", category="gym", muscle_groups=["back","biceps"],
            equipment="bodyweight", difficulty="intermediate", block="strength",
            instructions=["Dead hang start","Pull until chin clears bar","Lower with control"],
            coaching_cues=["Retract scapula first","Cross feet, squeeze glutes"],
            common_mistakes=["Kipping/swinging","Partial range of motion"],
            gym_connection="Crucial for clinch and takedown defense — back strength resists being pulled off balance.",
            default_sets=4, default_reps="8", default_rest_seconds=90, xp_reward=45
        ),
        Exercise(
            name="Overhead Press", category="gym", muscle_groups=["shoulders","triceps"],
            equipment="barbell", difficulty="intermediate", block="strength",
            instructions=["Bar from front rack","Squeeze glutes and core","Press directly overhead"],
            coaching_cues=["Tuck chin so bar clears face","Lock out fully"],
            common_mistakes=["Leaning back excessively","Flaring elbows too early"],
            gym_connection="Builds the shoulder strength that drives punching power and overhead clinch control.",
            default_sets=3, default_reps="8", default_rest_seconds=90, xp_reward=40
        ),
        Exercise(
            name="Farmers Carry", category="gym", muscle_groups=["core","grip","forearms"],
            equipment="dumbbell", difficulty="beginner", block="strength",
            instructions=["Pick up heavy dumbbells","Walk with upright posture, no swaying"],
            coaching_cues=["Pack shoulders down","Short quick steps"],
            common_mistakes=["Leaning to one side","Rounding shoulders forward"],
            gym_connection="Grip strength directly improves gi grips in BJJ and clinch control in Muay Thai.",
            default_sets=4, default_reps="40m", default_rest_seconds=90, xp_reward=50
        ),
        Exercise(
            name="Box Jump", category="gym", muscle_groups=["legs","glutes"],
            equipment="bodyweight", difficulty="intermediate", block="strength",
            instructions=["Quarter squat, swing arms","Jump and land softly on box"],
            coaching_cues=["Land quietly, absorb with legs","Full hip extension at top"],
            common_mistakes=["Landing with stiff knees"],
            gym_connection="Explosive power directly transfers to kicks and takedown bursts.",
            default_sets=4, default_reps="8", default_rest_seconds=90, xp_reward=45
        ),

        # ════════════════ MUAY THAI ════════════════
        Exercise(
            name="Teep (Push Kick)", category="muay-thai", muscle_groups=["legs","core"],
            equipment="bodyweight", difficulty="beginner", block="combat",
            instructions=["Lift lead knee to hip height","Extend leg, push through ball of foot","Snap leg back to guard"],
            coaching_cues=["Hips drive forward for power","Contact with ball of foot, not toes"],
            common_mistakes=["Pushing with toes — causes injury","No hip extension"],
            gym_connection="Squats and leg press build the hip extension power behind every teep.",
            default_sets=4, default_reps="10 each side", default_rest_seconds=60, xp_reward=40
        ),
        Exercise(
            name="Roundhouse Kick", category="muay-thai", muscle_groups=["legs","core","hips"],
            equipment="bodyweight", difficulty="beginner", block="combat",
            instructions=["Step offline at 45 degrees","Pivot hard on lead foot","Swing rear leg in wide arc","Contact with lower shin"],
            coaching_cues=["Arm swings opposite for power","Follow through, land in stance"],
            common_mistakes=["Kicking with foot instead of shin","No pivot on standing foot"],
            gym_connection="Squats build the base. Romanian deadlifts strengthen hamstrings for the whip.",
            default_sets=4, default_reps="10 each side", default_rest_seconds=60, xp_reward=50
        ),
        Exercise(
            name="Muay Thai Clinch Knees", category="muay-thai", muscle_groups=["core","shoulders","back"],
            equipment="bodyweight", difficulty="intermediate", block="combat",
            instructions=["Double collar tie","Pull head down, drive knee up","Rotate hip into the knee"],
            coaching_cues=["Maintain wrist control","Rise on toes for height"],
            common_mistakes=["Not pulling head down — reduces impact","Elbows flaring out"],
            gym_connection="Pull strength from rows powers the collar tie. Core strength from planks maintains clinch posture.",
            default_sets=4, default_reps="8 each side", default_rest_seconds=60, xp_reward=55
        ),
        Exercise(
            name="Shadowboxing (Muay Thai)", category="muay-thai", muscle_groups=["shoulders","core","full-body"],
            equipment="bodyweight", difficulty="beginner", block="combat",
            instructions=["Stay on toes, move constantly","Throw full combinations — punches, knees, kicks"],
            coaching_cues=["Breathe out on every strike","Return to guard after every combo"],
            common_mistakes=["Standing flat-footed","Dropping hands between combos"],
            gym_connection="Shoulder endurance from light high-rep pressing carries you through 5 rounds.",
            default_sets=5, default_reps="3 min rounds", default_rest_seconds=60, xp_reward=70
        ),

        # ════════════════ BOXING ════════════════
        Exercise(
            name="Jab", category="boxing", muscle_groups=["shoulders","core"],
            equipment="bodyweight", difficulty="beginner", block="combat",
            instructions=["Extend lead hand straight out","Rotate fist palm-down at extension","Snap back to guard"],
            coaching_cues=["Slight shoulder shrug protects chin","Push off rear foot slightly"],
            common_mistakes=["Dropping rear hand when jabbing","Telegraphing by cocking back"],
            gym_connection="Bench press and shoulder press build the pushing power and endurance behind the jab.",
            default_sets=4, default_reps="2 min", default_rest_seconds=45, xp_reward=30
        ),
        Exercise(
            name="Cross", category="boxing", muscle_groups=["shoulders","core","hips"],
            equipment="bodyweight", difficulty="beginner", block="combat",
            instructions=["Pivot on rear foot","Drive hip forward into punch","Shoulder rotates fully"],
            coaching_cues=["Hip leads, arm follows","Return along same path immediately"],
            common_mistakes=["Arm-punching only, no rotation","Not pivoting rear foot"],
            gym_connection="Hip rotation power comes from squats and deadlifts — direct transfer to cross power.",
            default_sets=4, default_reps="2 min", default_rest_seconds=45, xp_reward=35
        ),
        Exercise(
            name="Slip and Counter", category="boxing", muscle_groups=["core","legs"],
            equipment="bodyweight", difficulty="intermediate", block="combat",
            instructions=["Bend at knees slightly","Rotate torso, move head offline","Counter immediately from slipped position"],
            coaching_cues=["Bend knees not waist","Counter is not optional — slip then strike"],
            common_mistakes=["Bending at waist — slow to recover","Forgetting to counter"],
            gym_connection="Core stability from planks keeps you balanced through the slip and into the counter.",
            default_sets=3, default_reps="2 min", default_rest_seconds=45, xp_reward=45
        ),
        Exercise(
            name="Jab-Cross-Hook Combo", category="boxing", muscle_groups=["shoulders","core","hips"],
            equipment="bodyweight", difficulty="beginner", block="combat",
            instructions=["Jab (1), Cross (2), Left Hook (3)","Focus on hip rotation, not just arms"],
            coaching_cues=["Snap the jab, don't push it","Hook: elbow at 90 degrees, pivot foot"],
            common_mistakes=["Pausing between jab and shot"],
            gym_connection="Rotational core work like cable rotations directly improves combo power.",
            default_sets=4, default_reps="2 min", default_rest_seconds=45, xp_reward=50
        ),

        # ════════════════ WRESTLING ════════════════
        Exercise(
            name="Double Leg Takedown", category="wrestling", muscle_groups=["legs","core","full-body"],
            equipment="bodyweight", difficulty="beginner", block="combat",
            instructions=["Level change with knees, not back","Step lead foot outside opponent's","Wrap both legs, drive through"],
            coaching_cues=["Head outside the hip, never center","Drive through to a stand"],
            common_mistakes=["Head in the middle — guillotine risk","Bending at waist instead of knees"],
            gym_connection="80% leg drive — squats and deadlifts directly power this movement.",
            default_sets=5, default_reps="10 reps", default_rest_seconds=60, xp_reward=65
        ),
        Exercise(
            name="Single Leg Takedown", category="wrestling", muscle_groups=["legs","core","grip"],
            equipment="bodyweight", difficulty="intermediate", block="combat",
            instructions=["Penetration step between feet","Capture lead leg, wrap behind knee","Drive into finish"],
            coaching_cues=["Keep head up, chin off chest","Always drive forward after capture"],
            common_mistakes=["Head down — easy choke setup","Grabbing only ankle"],
            gym_connection="Strong pulling grip from farmers carry and deadlifts powers the finish.",
            default_sets=5, default_reps="8 each side", default_rest_seconds=60, xp_reward=60
        ),
        Exercise(
            name="Sprawl Drill", category="wrestling", muscle_groups=["core","legs","full-body"],
            equipment="bodyweight", difficulty="beginner", block="combat",
            instructions=["Drop hips back and down explosively","Drive weight onto opponent's shoulders","Recover to base immediately"],
            coaching_cues=["Hips low, chest down","Kick legs back fast"],
            common_mistakes=["Standing too upright when sprawling"],
            gym_connection="Hip flexor and core strength from hanging leg raises speeds up the sprawl reaction.",
            default_sets=4, default_reps="10 reps", default_rest_seconds=45, xp_reward=45
        ),

        # ════════════════ BJJ ════════════════
        Exercise(
            name="Closed Guard Retention", category="bjj", muscle_groups=["core","legs"],
            equipment="bodyweight", difficulty="beginner", block="combat",
            instructions=["Legs locked around waist, ankles crossed","Break posture pulling head to chest","Hips stay active, constantly adjusting"],
            coaching_cues=["Feet on hips to create space when needed"],
            common_mistakes=["Letting opponent posture up","Flat on back, no hip movement"],
            gym_connection="Hip flexor strength and inner thigh squeeze from squats power guard retention.",
            default_sets=4, default_reps="3 min", default_rest_seconds=60, xp_reward=50
        ),
        Exercise(
            name="Armbar from Guard", category="bjj", muscle_groups=["core","hips"],
            equipment="bodyweight", difficulty="intermediate", block="combat",
            instructions=["Control one arm with both hands","Swing leg over head, shin across throat","Bridge hips up, pull wrist down"],
            coaching_cues=["Knees pinch together to prevent escape","Control thumb-up position"],
            common_mistakes=["Knees apart — they posture and escape","Rushing the finish"],
            gym_connection="Glute bridges directly replicate the bridging motion used in the finish.",
            default_sets=3, default_reps="5 each side", default_rest_seconds=60, xp_reward=80
        ),
        Exercise(
            name="Hip Escape (Shrimping)", category="bjj", muscle_groups=["core","legs"],
            equipment="bodyweight", difficulty="beginner", block="combat",
            instructions=["On back, push off feet to create hip space","Drive hips away in a shrimp motion","Repeat to traverse the mat"],
            coaching_cues=["Use your far hand to push opponent's knee away"],
            common_mistakes=["Using arms instead of hips for power"],
            gym_connection="Core rotational strength directly improves shrimping speed and guard recovery.",
            default_sets=4, default_reps="10 each side", default_rest_seconds=45, xp_reward=40
        ),

        # ════════════════ CONDITIONING ════════════════
        Exercise(
            name="Horse Stance Hold", category="conditioning", muscle_groups=["legs","core"],
            equipment="bodyweight", difficulty="beginner", block="conditioning",
            instructions=["Feet wider than shoulder width, toes slightly out","Lower into squat, thighs parallel","Hold position for time"],
            coaching_cues=["Knees track over toes","Breathe steadily"],
            common_mistakes=["Knees caving inward","Leaning forward"],
            gym_connection="Same isometric leg strength as wall sits — improves kick base and takedown defense.",
            default_sets=3, default_reps="60s hold", default_rest_seconds=60, xp_reward=40
        ),
        Exercise(
            name="Rice Bucket Training", category="conditioning", muscle_groups=["forearms","grip"],
            equipment="rice_bucket", difficulty="beginner", block="conditioning",
            instructions=["Fill bucket with uncooked rice","Plunge hand in, open/close fist repeatedly","Rotate finger spreads, twists, digs"],
            coaching_cues=["Controlled movements, not rushed"],
            common_mistakes=["Going too fast, losing form"],
            gym_connection="Builds grip endurance for gi grips in BJJ and clinch control in Muay Thai.",
            default_sets=3, default_reps="2 min", default_rest_seconds=45, xp_reward=30
        ),
        Exercise(
            name="Tiger Push-Up", category="conditioning", muscle_groups=["chest","shoulders","core"],
            equipment="bodyweight", difficulty="intermediate", block="conditioning",
            instructions=["Start in downward dog-like position","Bend elbows, lower head toward ground","Push through to extended cobra position"],
            coaching_cues=["Move fluidly between positions"],
            common_mistakes=["Rushing without control"],
            gym_connection="Builds shoulder durability needed for sprawl defense.",
            default_sets=3, default_reps="10", default_rest_seconds=60, xp_reward=45
        ),
        Exercise(
            name="One Leg Squat (Pistol Squat)", category="conditioning", muscle_groups=["legs","core"],
            equipment="bodyweight", difficulty="advanced", block="conditioning",
            instructions=["Stand on one leg, extend other forward","Lower into full squat on standing leg","Drive back up to standing"],
            coaching_cues=["Use arms for counterbalance"],
            common_mistakes=["Losing balance, rushing descent"],
            gym_connection="Unilateral strength improves single-leg stability for kicks and sprawl recovery.",
            default_sets=3, default_reps="6 each leg", default_rest_seconds=90, xp_reward=55
        ),
        Exercise(
            name="Burpees", category="conditioning", muscle_groups=["full-body","core"],
            equipment="bodyweight", difficulty="beginner", block="conditioning",
            instructions=["Drop to push-up position, chest to floor","Push up, jump with hands overhead"],
            coaching_cues=["Pace yourself — this is conditioning"],
            common_mistakes=["Sacrificing range of motion for speed"],
            gym_connection="Simulates getting knocked down and getting back up — direct fight conditioning.",
            default_sets=4, default_reps="15", default_rest_seconds=45, xp_reward=40
        ),
        Exercise(
            name="Neck Bridges", category="conditioning", muscle_groups=["neck","core"],
            equipment="bodyweight", difficulty="intermediate", block="conditioning",
            instructions=["On back, push up onto top of head","Hold position, build to rolling bridges"],
            coaching_cues=["Start with static holds before rolling"],
            common_mistakes=["Rolling too soon without base strength"],
            gym_connection="Critical for wrestlers and BJJ players — prevents neck injuries from takedowns.",
            default_sets=3, default_reps="30s hold", default_rest_seconds=60, xp_reward=35
        ),
    ]

    db.add_all(exercises)
    db.commit()
    db.close()
    print(f"Seeded {len(exercises)} exercises")

if __name__ == "__main__":
    seed()