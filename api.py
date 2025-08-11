@app.route('/api/products')
def api_products():
    products = Product.query.all()
    return jsonify([p.serialize() for p in products])
