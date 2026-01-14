db = db.getSiblingDB('books');
db.createCollection('bookstore');
db.bookstore.deleteMany({});
db.bookstore.insertMany([
    {
        isbn: "0596159900",
        title: "Head First HTML and CSS",
        year: 2012,
        price: 26.78,
        page: 768,
        category: "IT",
        coverPhoto: "images/head.first.html.and.css.png",
        publisher: {
            name: "O'Reilly Media",
            country: "USA"
        },
        author: {
            name: "Elisabeth Robson",
            email: "elisabeth@oreilly.com"
        }
    },
    {
        isbn: "978-1449369279",
        title: "WebSocket",
        year: 2015,
        price: 23.99,
        page: 144,
        category: "IT",
        coverPhoto: "images/websocket.jpg",
        publisher: {
            name: "O'Reilly Media",
            country: "USA"
        },
        author: {
            name: "Andrew Lombardi",
            email: "andrew@oreilly.com"
        }
    },
    {
        isbn: "1783987987",
        title: "Mastering JavaScript Design Patterns",
        year: 2014,
        price: 49.49,
        page: 290,
        category: "IT",
        coverPhoto: "images/javascript.patterns.jpg",
        publisher: {
            name: "Packt Publishing",
            country: "UK"
        },
        author: {
            name: "Simon Timms",
            email: "simon@packt.com"
        }
    },
    {
        isbn: "978-1491950357",
        title: "Building Microservices",
        year: 2015,
        price: 39.99,
        page: 280,
        category: "IT",
        coverPhoto: "images/microservices.png",
        publisher: {
            name: "O'Reilly Media",
            country: "USA"
        },
        author: {
            name: "Sam Newman",
            email: "sam@oreilly.com"
        }
    },
    {
        isbn: "978-1492056478",
        title: "Kubernetes Up & Running",
        year: 2019,
        price: 45.99,
        page: 278,
        category: "IT",
        coverPhoto: "images/kubernetes.jpg",
        publisher: {
            name: "O'Reilly Media",
            country: "USA"
        },
        author: {
            name: "Brendan Burns",
            email: "brendan@google.com"
        }
    },
    {
        isbn: "978-1449373320",
        title: "Flask Web Development",
        year: 2018,
        price: 35.99,
        page: 316,
        category: "IT",
        coverPhoto: "images/flask.jpg",
        publisher: {
            name: "O'Reilly Media",
            country: "USA"
        },
        author: {
            name: "Miguel Grinberg",
            email: "miguel@flask.com"
        }
    },
    {
        isbn: "978-1617294433",
        title: "MongoDB in Action",
        year: 2016,
        price: 44.99,
        page: 480,
        category: "IT",
        coverPhoto: "images/mongodb.jpg",
        publisher: {
            name: "Manning Publications",
            country: "USA"
        },
        author: {
            name: "Kyle Banker",
            email: "kyle@manning.com"
        }
    },
    {
        isbn: "978-0134685991",
        title: "Clean Architecture",
        year: 2017,
        price: 34.99,
        page: 432,
        category: "IT",
        coverPhoto: "images/clean.architecture.jpg",
        publisher: {
            name: "Prentice Hall",
            country: "USA"
        },
        author: {
            name: "Robert C. Martin",
            email: "unclebob@cleancoder.com"
        }
    },
    {
        isbn: "978-1491954386",
        title: "Python for Data Analysis",
        year: 2017,
        price: 39.99,
        page: 544,
        category: "Data Science",
        coverPhoto: "images/python.data.jpg",
        publisher: {
            name: "O'Reilly Media",
            country: "USA"
        },
        author: {
            name: "Wes McKinney",
            email: "wes@python.org"
        }
    }
]);
print("BOOKSTORE Database Initialized!");
print("Total books inserted: " + db.bookstore.countDocuments());
print("\nBooks in collection:");
db.bookstore.find({}, { title: 1, category: 1, price: 1 }).forEach(printjson);
