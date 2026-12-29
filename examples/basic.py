"""Run with: PYTHONPATH=src python examples/basic.py"""

from dallah import pour_schedule, qahwa_for_guests, scale_recipe

plan = scale_recipe("v60", coffee_g=20)
print(f"{plan.method}: {plan.coffee_g:g} g coffee, {plan.water_g:g} g water")

for stage in pour_schedule(plan.water_g, coffee_g=plan.coffee_g):
    print(f"  {stage['stage']}: scale reads {stage['target_g']:g} g")

qahwa = qahwa_for_guests(6)
print(f"Qahwa for 6: {qahwa.water_ml:g} ml water, {qahwa.coffee_g:g} g coffee, "
      f"{qahwa.cardamom_g:g} g cardamom")
