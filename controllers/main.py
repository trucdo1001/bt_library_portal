from odoo import http
from odoo.http import request

class LibraryPortalController(http.Controller):

    # ==========================================
    # PHẦN 2: CONTROLLER HTTP
    # ==========================================

    @http.route('/library/books', type='http', auth='public', website=True)
    def list_books(self, **kwargs):
        # ĐÃ SỬA: Lấy toàn bộ sách ra (bỏ bộ lọc state = available)
        books = request.env['library.book'].sudo().search([])
        return request.render('library_portal.books_list_template', {'books': books})

    @http.route('/library/book/<int:id>', type='http', auth='public', website=True)
    def book_detail(self, id, **kwargs):
        book = request.env['library.book'].sudo().browse(id)
        if not book.exists():
            return request.not_found() 
        return request.render('library_portal.book_detail_template', {'book': book})

    @http.route('/library/borrow/<int:book_id>', type='http', auth='public', website=True)
    def borrow_form(self, book_id, **kwargs):
        book = request.env['library.book'].sudo().browse(book_id)
        # Chặn bảo mật: Lỡ user cố tình gõ link mượn sách đã hết
        if not book.exists() or book.quantity <= 0:
            return request.redirect('/library/books')
        
        return request.render('library_portal.borrow_form_template', {
            'book': book,
            'errors': {}, 
            'form_data': {} 
        })

    @http.route('/library/borrow/submit', type='http', auth='public', methods=['POST'], website=True, csrf=True)
    def borrow_submit(self, **post):
        name = post.get('name', '').strip()
        email = post.get('email', '').strip()
        phone = post.get('phone', '').strip()
        book_id = int(post.get('book_id', 0))

        book = request.env['library.book'].sudo().browse(book_id)

        errors = {}
        if not name:
            errors['name'] = "Tên không được để trống."
        if '@' not in email:
            errors['email'] = "Email không hợp lệ (phải chứa ký tự '@')."

        if errors:
            return request.render('library_portal.borrow_form_template', {
                'book': book,
                'errors': errors,
                'form_data': post
            })

        new_request = request.env['library.borrow.request'].sudo().create({
            'name': name,
            'email': email,
            'phone': phone,
            'book_id': book.id,
        })

        return request.redirect(f'/library/borrow/thank-you?id={new_request.id}')

    @http.route('/library/borrow/thank-you', type='http', auth='public', website=True)
    def borrow_thank_you(self, id, **kwargs):
        return request.render('library_portal.thank_you_template', {'request_id': id})


    # ==========================================
    # PHẦN 3: CONTROLLER JSON (API)
    # ==========================================

    @http.route('/api/library/books', type='jsonrpc', auth='public', methods=['POST'])
    def api_get_books(self, **kwargs):
        books = request.env['library.book'].sudo().search([])
        return [{
            'id': b.id,
            'name': b.name,
            'author': b.author,
            'quantity': b.quantity,
            'state': b.state
        } for b in books]

    @http.route('/api/library/borrow', type='jsonrpc', auth='public', methods=['POST'])
    def api_create_borrow(self, name, email, phone, book_id, **kwargs):
        book = request.env['library.book'].sudo().browse(book_id)
        if not book.exists() or book.quantity <= 0:
            return {"success": False, "error": "Sách không tồn tại hoặc đã hết số lượng."}

        new_req = request.env['library.borrow.request'].sudo().create({
            'name': name,
            'email': email,
            'phone': phone,
            'book_id': book.id,
        })
        return {"success": True, "request_id": new_req.id}

    @http.route('/api/library/my-requests', type='jsonrpc', auth='user', methods=['POST'])
    def api_my_requests(self, **kwargs):
        user_email = request.env.user.email 
        if not user_email:
            return []

        requests = request.env['library.borrow.request'].search([('email', '=', user_email)])
        return [{
            'id': r.id,
            'book_name': r.book_id.name,
            'state': r.state,
            'request_date': r.request_date
        } for r in requests]