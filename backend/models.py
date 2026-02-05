from datetime import datetime

class Customer:
    def __init__(self, customer_id, name, phone, email=None, address=None):
        self.customer_id = customer_id
        self.name = name
        self.phone = phone
        self.email = email
        self.address = address

class Vehicle:
    def __init__(self, vehicle_id, customerid, make, model, year, vehicle_type):
        self.vehicle_id = vehicle_id
        self.customerid = customerid
        self.make = make
        self.model = model
        self.year = year
        self.type = vehicle_type

class ServiceBooking:
    def __init__(self, booking_id, vehicleid, booking_date, service_type_id, total_amount, status):
        self.booking_id = booking_id
        self.vehicleid = vehicleid
        self.booking_date = booking_date
        self.service_type_id = service_type_id
        self.total_amount = total_amount
        self.status = status