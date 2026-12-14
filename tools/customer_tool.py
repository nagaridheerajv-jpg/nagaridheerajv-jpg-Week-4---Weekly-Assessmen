
# Mock CRM customer data

customers = {
    "C101": {
        "customer_id": "C101",
        "name": "Rahul",
        "email": "rahul@gmail.com",
        "phone": "9876543210"
    },

    "C102": {
        "customer_id": "C102",
        "name": "Priya",
        "email": "priya@gmail.com",
        "phone": "9876543211"
    },

    "C103": {
        "customer_id": "C103",
        "name": "Arjun",
        "email": "arjun@gmail.com",
        "phone": "9876543212"
    }
}


def get_customer(customer_id):

    customer = customers.get(customer_id)

    if customer is None:
        return {
            "success": False,
            "data": None,
            "error": "Customer not found"
        }

    return {
        "success": True,
        "data": customer
    }


# Test
if __name__ == "__main__":

    print(get_customer("C101"))

    print(get_customer("C999"))
