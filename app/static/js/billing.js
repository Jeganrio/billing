function addItem() {
    const container = document.getElementById("items");
    if (!container) {
        console.error("Cannot find #items");
        return;
    }

    const row = document.createElement("div");
    row.className = "item";
    row.style.marginBottom = "15px";
    row.style.padding = "12px";
    row.style.border = "1px solid #ccc";
    row.style.background = "#f9f9f9";
    row.innerHTML = `
        Product ID: 
        <input type="text" name="product_id[]" required placeholder="P001" style="width:140px; padding:8px; margin:0 15px;">
        Quantity:   
        <input type="number" name="quantity[]" min="1" required value="1" style="width:90px; padding:8px;">
    `;
    container.appendChild(row);
}