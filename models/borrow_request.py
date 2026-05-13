from odoo import models, fields

class LibraryBorrowRequest(models.Model):
    _name = 'library.borrow.request'
    _description = 'Yêu cầu mượn sách'

    name = fields.Char(string='Tên người mượn', required=True) # Sửa thêm required=True để match controller
    email = fields.Char(string='Email', required=True)
    phone = fields.Char(string='Số điện thoại')
    book_id = fields.Many2one('library.book', string='Sách', required=True)
    request_date = fields.Datetime(string='Ngày yêu cầu', default=fields.Datetime.now)
    state = fields.Selection([
        ('draft', 'Nháp'),
        ('confirmed', 'Đã xác nhận'),
        ('rejected', 'Bị từ chối')
    ], string='Trạng thái', default='draft')