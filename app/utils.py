import json
import os
from datetime import datetime

def convert_to_api_format(booking_cache):
    """将数据库对象转换为API格式"""
    data = booking_cache.raw_data.copy() if booking_cache.raw_data else {}
    
    # 确保所有字段存在
    data['shipReference'] = booking_cache.ship_reference
    data['shipToken'] = booking_cache.ship_token
    data['canIssueTicketChecking'] = booking_cache.can_issue_ticket_checking
    data['expiryTime'] = booking_cache.expiry_time
    data['duration'] = booking_cache.duration
    
    # 添加缓存元数据
    data['_cache'] = {
        'cached_at': booking_cache.updated_at.isoformat(),
        'is_expired': booking_cache.is_expired,
        'hit_count': booking_cache.hit_count
    }
    
    return data

def create_sample_data(file_path):
    """创建示例数据文件"""
    sample_data = {
        "shipReference": "ABCDEF",
        "shipToken": "AAAABBBCCCCDDD",
        "canIssueTicketChecking": False,
        "expiryTime": int(datetime.now().timestamp()) + 86400,  # 24小时后过期
        "duration": 2430,
        "segments": [
            {
                "id": 1,
                "originAndDestinationPair": {
                    "destination": {
                        "code": "BBB",
                        "displayName": "BBB DisplayName",
                        "url": "www.ship.com"
                    },
                    "destinationCity": "AAA",
                    "origin": {
                        "code": "AAA",
                        "displayName": "AAA DisplayName",
                        "url": "www.ship.com"
                    },
                    "originCity": "BBB"
                }
            },
            {
                "id": 2,
                "originAndDestinationPair": {
                    "destination": {
                        "code": "CCC",
                        "displayName": "CCC DisplayName",
                        "url": "www.ship.com"
                    },
                    "destinationCity": "CCC",
                    "origin": {
                        "code": "BBB",
                        "displayName": "BBB DisplayName",
                        "url": "www.ship.com"
                    },
                    "originCity": "BBB"
                    }
                }
            ]
        }
    
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(sample_data, f, ensure_ascii=False, indent=2)
    
    print(f"示例数据文件已创建: {file_path}")
    return sample_data

def validate_json_data(data):
    """验证JSON数据格式"""
    required_fields = ['shipReference', 'shipToken', 'expiryTime', 'duration', 'segments']
    
    for field in required_fields:
        if field not in data:
            return False, f"缺少必要字段: {field}"
    
    if not isinstance(data['segments'], list):
        return False, "segments必须是数组"
    
    return True, "数据格式正确"