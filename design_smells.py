
# Bad version ( everything crqammed into one class)
class BadManager:
    """
    DESIGN SMELLS present in this class:
    1. Rigidity   — change payment rules → touch this class
    2. Fragility  — change email format  → might break hiring
    3. Immobility — can't reuse the tax calc anywhere else
    4. Opacity    — class named 'Manager' does 5 unrelated things
    """

    def __init__(self):
        self.employees = []
        self.db_conn = None          # Why is a manager holding a DB connection?

    def hire(self, name: str, salary: float):
        # Responsibility 1: business logic
        emp = {"name": name, "salary": salary}
        self.employees.append(emp)

        # Responsibility 2: persistence
        if self.db_conn:
            self.db_conn.execute(
                f"INSERT INTO employees VALUES ('{name}', {salary})"
            )

        # Responsibility 3: email notification
        import smtplib
        server = smtplib.SMTP("smtp.company.com")
        server.sendmail("hr@co.com", "ceo@co.com", f"New hire: {name}")

        # Responsibility 4: file logging
        with open("log.txt", "a") as f:
            f.write(f"Hired {name} at salary {salary}\n")

        # Responsibility 5: tax calculation
        annual_tax = salary * 0.3
        print(f"Estimated annual tax: ${annual_tax:.2f}")

    def fire(self, name: str):
        self.employees = [e for e in self.employees if e["name"] != name]
        # ... more mixed responsibilities below ...
        

# Refactored version

class Employee:
    """Owns: employee data only."""
    def __init__(self, name: str, salary: float):
        self.name   = name
        self.salary = salary

    def annual_tax_estimate(self, rate: float = 0.3) -> float:
        return self.salary * rate

    def __repr__(self):
        return f"Employee(name={self.name!r}, salary={self.salary})"


class EmployeeRepository:
    """Owns: persisting / retrieving employees."""
    def __init__(self, db_conn=None):
        self._conn = db_conn
        self._store: list[Employee] = []

    def save(self, emp: Employee):
        self._store.append(emp)
        if self._conn:
            self._conn.execute(
                "INSERT INTO employees VALUES (?, ?)", (emp.name, emp.salary)
            )

    def remove(self, name: str):
        self._store = [e for e in self._store if e.name != name]

    def all(self) -> list[Employee]:
        return list(self._store)


class HRNotifier:
    """Owns: sending HR-related notifications."""
    def notify_hire(self, emp: Employee):
        print(f"[EMAIL] Notifying CEO: {emp.name} has been hired.")
        # Real implementation would use smtplib here

    def notify_termination(self, emp: Employee):
        print(f"[EMAIL] Notifying CEO: {emp.name} has left the company.")


class AuditLogger:
    """Owns: writing audit trail entries."""
    def log(self, message: str):
        with open("audit.log", "a") as f:
            f.write(message + "\n")
        print(f"[LOG] {message}")


class HiringService:
    """
    Owns: orchestrating the hiring workflow.
    Delegates each sub-task to a specialist class.
    """
    def __init__(
        self,
        repo: EmployeeRepository,
        notifier: HRNotifier,
        logger: AuditLogger,
    ):
        self._repo     = repo
        self._notifier = notifier
        self._logger   = logger

    def hire(self, name: str, salary: float) -> Employee:
        emp = Employee(name, salary)
        self._repo.save(emp)
        self._notifier.notify_hire(emp)
        self._logger.log(f"Hired {emp.name} at ${emp.salary:,.2f}")
        return emp

    def terminate(self, name: str):
        self._repo.remove(name)
        emp = Employee(name, 0)          # lightweight — just for notification
        self._notifier.notify_termination(emp)
        self._logger.log(f"Terminated {name}")
        
        
# Demo / manual test
if __name__ == "__main__":
    repo     = EmployeeRepository()
    notifier = HRNotifier()
    logger   = AuditLogger()
    service  = HiringService(repo, notifier, logger)

    alice = service.hire("Alice", 75_000)
    bob   = service.hire("Bob",   90_000)

    print("\nAll employees:")
    for e in repo.all():
        print(f"  {e}  |  tax estimate: ${e.annual_tax_estimate():,.2f}")

    service.terminate("Bob")
    print("\nAfter termination:", repo.all())                