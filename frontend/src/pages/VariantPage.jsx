import React, { useState } from "react";
import API from "../api";

const VariantPage = ({ productId }) => {

  const [form, setForm] = useState({
    variant_name: "",
    variant_value: "",
    description: "",
    price: "",
    image: ""
  });

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async () => {
    await API.post("/variants", {
      ...form,
      product_id: productId
    });

    alert("Variant Added Successfully");
  };

  return (
    <div className="variant-container">
      <h2>Add Variant</h2>

      <input name="variant_name" placeholder="Variant Name (Size/Color)" onChange={handleChange}/>
      <input name="variant_value" placeholder="Variant Value (M/L/Red)" onChange={handleChange}/>
      <input name="description" placeholder="Description" onChange={handleChange}/>
      <input name="price" placeholder="Price" onChange={handleChange}/>
      <input name="image" placeholder="Image URL" onChange={handleChange}/>

      <button onClick={handleSubmit}>Save Variant</button>
    </div>
  );
};

export default VariantPage;