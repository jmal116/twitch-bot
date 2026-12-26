# twitch-bot

This is a chatbot I use for my stream at https://www.twitch.tv/jmal116

## How do I use the channel point redemptions?

### Text To Speech

Just put in some text and the bot will read it.

I do have the ability to skip redemptions with blatantly offensive text. If you make me use it, you will be banned.

### Change Mega Health/Energy Display

Changes the settings for how the additional resource row for mega health and mega energy are displayed. You can modify the horizontal and veritcal placement, as well as the size of the cells.

You can see the current values of these settings (as of the start of this stream) in [current_rando_settings.txt](/current_rando_settings.txt).

Expected input format is 3 numbers, separated by commas. These values modify the settings `Temp Row Spacing`, `Temp Row Horizontal Offset`, and `Temp Row Scale`. The scale variable must be between 0.2 and 2.0. For example, the input `0.8, 0, 0.7` would set the vertical spacing of the temp row to 0.8, the horizontal offset to 0, and the scale of the cells to 0.7.

### Change Pickup Background Color

Changes the color of the box surrounding the pickup names every time I get a pickup. This applies to pickups that I find for my own game (which is most of them, unless I'm playing a multiworld). You can specify an RGB value along with an alpha value for transparency.

You can see the current color of the box (as of the start of this stream) in [current_rando_settings.txt](/current_rando_settings.txt).

Expected input format is a color, either as a hex code or as separate numbers for RBG. You can use a color picker to easily get these codes, such as the one at https://htmlcolorcodes.com/color-picker/. You can optionally supply an alpha component. Examples of valid input:
* `FFFFFF` - Full white background, probably making all the pickup names completely unreadable
* `FFFFFF00` - Full white background, but with 0% opacity
* `#FF0000` - Full red background
* `0, 255, 0` - Full green background
* `0, 0, 255, 125` - Full blue background, with ~50% opacity

### Change Multiworld Pickup Background Color

This functions identically to the previous reward, except it only changes the background color for other player's pickups in a multiworld game.

I sometimes play Ori in APs off stream, so this reward will probably just mess with me at a later date but it's unlikely to come up very frequently on stream.

### Add an experience name

Many experience pickups do not say "experience" as the pickup name, instead they choose a random name from a list. This reward adds an entry to that list, which I will never manually remove. At some point in the future you will see this experience name pop up in my game without warning, and it will probably stay there forever unless someone else decides they really don't like it and chooses to remove it themselves.

The current list of experience names (as of the start of this stream) is in [current_exp_names.txt](/current_exp_names.txt).

The game interprets some characters specially, allowing for you to change the color of the text in limited ways. For the most part, the [guide to formatting SH pickups](https://github.com/sparkle-preference/OriDERandomizer/blob/master/SH%20Format.txt) is appicable here, except for things like flags and message box settings that affect the whole message box. Some basic examples:
* `@Sunstone@` - This text is red
* `*Fake Water Veins*` - This text is blue
* `#Good Lucks#` - This text is orange
* `$Skills$` - This text is green

### Remove an experience name

If someone really made you mad, you can remove the expereience name they added to the list of random experience names from the previous reward. The text needs to match exactly, but the bot will refund your points if you type something incorrectly.

The current list of experience names (as of the start of this stream) is in [current_exp_names.txt](/current_exp_names.txt).

### Rename ANY pickup

This does exactly what it says, and is extremely flexible. The randomizer supports overriding the name of pretty much any pickup (and some things that aren't pickups), and this reward lets you add any new rule to the config file.

The current list of pickup rules (as of the start of this stream), as well as a full explanation of how the game will interpret all rules and the different pickups you can override, is in [current_pickup_names.txt](/current_pickup_names.txt).

To use this reward, you must input a new rule in format `CODE|ID: new name`. Your new rule will be added to any existing rules for that item. My bot can only do some basic validation to make sure that the format is correct. While I will make an effort to ensure that anything you enter will be interpretted by the game, I can't verify you put in the item code you intended or that the special formatting you use is correct. There are some item codes (like RB IDs) where I can't guarantee what you put in will actually be displayed by the game.

For the most part, the [guide to formatting SH pickups](https://github.com/sparkle-preference/OriDERandomizer/blob/master/SH%20Format.txt) is appicable here, except for things like flags and message box settings that affect the whole message box.

Some examples of valid inputs, see [current_pickup_names.txt](/current_pickup_names.txt) for full instructions:
* `EX|1: Thanks, Torin` - Renames the 1 xp pickup. Other ID numbers target other xp values.
* `EV|3: #it fucken WIMDY#` - Renames wind restored. Other ID numbers target other world events (clean water, warmth returned, water vein, gumon seal, sunstone)
* `SK|5: Wall Interaction` - Renames double jump. Other ID numbers target other skills
* `TP|Horu: @The Big Boi Play@` - Renames the Horu teleporter. Other ID strings target other teleporters.
* `MS|1: A normal amount of mapstones` - Renames mapstone pickups. HC = health cell, EC = energy cell, AC = ability cell, KS = keystone
* `MS|1=5-11: A suspicious amount of mapstones` - Renames the pickup for when I get a lot of mapstone.
* `RB|12: The correct number of jumps` - Renames extra double jump. Other ID numbers target other bonus skills, full list is at https://github.com/sparkle-preference/OriDERandomizer/blob/master/RandomizerItemIDs.txt. Note that only bonus skills I can actually get through a pickup will be affected by this redemption. For exmaple, this means adding a rule for `RB|219` would do nothing, since this corresponds to sense, which cannot be found in a pickup in normal circumstances.
* `WT|Blackroot: Dropped Grenade` - Renames a world tour relic for a given zone. Other ID strings change which zone is renamed.
* `WarpTipExperienced: Why do they call it oven when you of in the cold food of out hot eat the food?` - WarpTipEncouraging is also supported. Note that I do not play with the new player tips enabled.
* `EN|527,-43: Doory McDoorface` - Renames the Ginso Outer Door (so this message displays when I walk into ginso from swamp, even with entrance shuffle enabled)

### Ban yourself

Only one way to find out ( ͡° ͜ʖ ͡°)