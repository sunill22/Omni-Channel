import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

const ProductFilter = () => {

  const navigate = useNavigate();

  const [filters, setFilters] = useState({
    name: "",
    brand: "",
    sku: "",
    category: "",
    min_price: "",
    max_price: "",
    in_stock: ""   // ✅ FIXED (was stock)
  });

  // handle input change
  const handleChange = (e) => {

    const { name, value } = e.target;

    setFilters({
      ...filters,
      [name]: value
    });
  };


  // apply filter
  const handleFilter = () => {

    // remove empty fields
    const cleanFilters = {};

    Object.keys(filters).forEach((key) => {

      if (filters[key] !== "") {

        cleanFilters[key] = filters[key];

      }

    });

    const query = new URLSearchParams(cleanFilters).toString();

    navigate(`/products?${query}`);

  };


  return (

    <div className="container mt-4">

      <h2 className="fw-bold mb-4">Filter Products</h2>

      <div className="card p-4 shadow">

        <div className="row g-3">


          {/* Name */}
          <div className="col-md-4">
            <label>Name</label>
            <input
              type="text"
              name="name"
              className="form-control"
              onChange={handleChange}
            />
          </div>


          {/* Brand */}
          <div className="col-md-4">
            <label>Brand</label>
            <input
              type="text"
              name="brand"
              className="form-control"
              onChange={handleChange}
            />
          </div>


          {/* SKU */}
          <div className="col-md-4">
            <label>SKU</label>
            <input
              type="text"
              name="sku"
              className="form-control"
              onChange={handleChange}
            />
          </div>


          {/* Category */}
          <div className="col-md-4">
            <label>Category</label>
            <input
              type="text"
              name="category"
              className="form-control"
              onChange={handleChange}
            />
          </div>


          {/* Min Price */}
          <div className="col-md-4">
            <label>Min Price</label>
            <input
              type="number"
              name="min_price"
              className="form-control"
              onChange={handleChange}
            />
          </div>


          {/* Max Price */}
          <div className="col-md-4">
            <label>Max Price</label>
            <input
              type="number"
              name="max_price"
              className="form-control"
              onChange={handleChange}
            />
          </div>


          {/* In Stock */}
          <div className="col-md-4">
            <label>Stock Status</label>

            <select
              name="in_stock"
              className="form-control"
              onChange={handleChange}
            >
              <option value="">All</option>
              <option value="true">In Stock</option>
              <option value="false">Out of Stock</option>
            </select>

          </div>


        </div>


        <div className="mt-4 d-flex gap-2">

          <button
            className="btn btn-primary"
            onClick={handleFilter}
          >
            Apply Filter
          </button>

          <button
            className="btn btn-secondary"
            onClick={() => navigate("/products")}
          >
            Cancel
          </button>

        </div>

      </div>

    </div>

  );

};

export default ProductFilter;