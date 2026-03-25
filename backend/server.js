const express = require("express");
const mysql = require("mysql2");
const cors = require("cors");

const app = express();
app.use(cors());
app.use(express.json());

/* ✅ CONNECT TO MYSQL */
const db = mysql.createConnection({
  host: "localhost",
  user: "root",            // your MySQL username
  password: "your_password",  // 🔥 put your MySQL password here
  database: "omni_pro",
});

db.connect((err) => {
  if (err) {
    console.error("Database connection failed ❌", err);
  } else {
    console.log("Connected to MySQL Database ✅");
  }
});

/* ✅ TEST ROUTE */
app.get("/", (req, res) => {
  res.send("Backend is running 🚀");
});

/* ✅ GET ALL PRODUCTS */
app.get("/products", (req, res) => {
  db.query("SELECT * FROM products", (err, results) => {
    if (err) {
      res.status(500).json({ error: err });
    } else {
      res.json(results);
    }
  });
});

/* ✅ ADD PRODUCT */
app.post("/add-product", (req, res) => {
  const { name, description, price, stock, sku } = req.body;

  const sql = `
    INSERT INTO products (name, description, price, stock, sku)
    VALUES (?, ?, ?, ?, ?)
  `;

  db.query(sql, [name, description, price, stock, sku], (err, result) => {
    if (err) {
      console.error(err);
      res.status(500).json({ message: "Error inserting product" });
    } else {
      res.json({ message: "Product added successfully ✅" });
    }
  });
});

/* ✅ START SERVER */
app.listen(5000, () => {
  console.log("Server running on port 5000 🚀");
});