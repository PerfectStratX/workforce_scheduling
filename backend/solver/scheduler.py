"""
CP-SAT scheduler — Day 1 skeleton.

Solves: assign N employees to shifts across D days, with constraints:
  - Each shift slot filled
  - No employee works 2 shifts in same day
  - Min 10 hours rest between shifts (Fair Workweek compliance)
  - Max 5 shifts per week per employee

This is the LEGAL compliance engine — Fair Workweek rules are HARD constraints,
not LLM suggestions.
"""
from ortools.sat.python import cp_model
from models.schemas import ShiftAssignment, ScheduleResult
import time


def solve_schedule(num_employees: int = 50, num_days: int = 7, shifts_per_day: int = 3) -> ScheduleResult:
    """
    num_employees: workers to schedule
    num_days: planning horizon (days)
    shifts_per_day: typically 3 (morning, evening, night)
    """
    start = time.time()

    model = cp_model.CpModel()

    # Decision variable: shifts[e][d][s] = 1 if employee e works shift s on day d
    shifts = {}
    for e in range(num_employees):
        for d in range(num_days):
            for s in range(shifts_per_day):
                shifts[(e, d, s)] = model.NewBoolVar(f"shift_e{e}_d{d}_s{s}")

    # Constraint 1: Each shift slot has exactly 1 employee (scale up for larger teams)
    for d in range(num_days):
        for s in range(shifts_per_day):
            model.Add(sum(shifts[(e, d, s)] for e in range(num_employees)) >= 1)

    # Constraint 2: No employee works 2 shifts in same day
    for e in range(num_employees):
        for d in range(num_days):
            model.Add(sum(shifts[(e, d, s)] for s in range(shifts_per_day)) <= 1)

    # Constraint 3: Max 5 shifts per week (Fair Workweek / fatigue)
    for e in range(num_employees):
        model.Add(sum(shifts[(e, d, s)] for d in range(num_days) for s in range(shifts_per_day)) <= 5)

    # Constraint 4: Min rest between shifts — if employee works night shift (s=2),
    # they cannot work morning (s=0) next day. Simplified 10-hour rule.
    for e in range(num_employees):
        for d in range(num_days - 1):
            model.Add(shifts[(e, d, 2)] + shifts[(e, d + 1, 0)] <= 1)

    # Objective: minimize total shifts (balances load — refine later)
    model.Minimize(sum(shifts[(e, d, s)] for e in range(num_employees)
                       for d in range(num_days) for s in range(shifts_per_day)))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 5.0  # Hard timeout
    solver.parameters.num_search_workers = 8     # Use all vCPUs
    status = solver.Solve(model)

    status_map = {
        cp_model.OPTIMAL: "OPTIMAL",
        cp_model.FEASIBLE: "FEASIBLE",
        cp_model.INFEASIBLE: "INFEASIBLE",
        cp_model.UNKNOWN: "UNKNOWN",
    }

    assignments = []
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        for e in range(num_employees):
            for d in range(num_days):
                for s in range(shifts_per_day):
                    if solver.Value(shifts[(e, d, s)]) == 1:
                        assignments.append(ShiftAssignment(employee_id=e, day=d, shift=s))

    solve_ms = int((time.time() - start) * 1000)
    return ScheduleResult(
        assignments=assignments,
        solve_time_ms=solve_ms,
        status=status_map.get(status, "UNKNOWN"),
    )
