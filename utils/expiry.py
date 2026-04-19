from datetime import date

def check_expiry(membership):
    return (membership.expiry_date - date.today()).days