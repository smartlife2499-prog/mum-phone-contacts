import 'dart:convert';

import 'package:flet/flet.dart';
import 'package:flutter_contacts/flutter_contacts.dart';

class Extension extends FletExtension {
  @override
  FletService? createService(Control control) {
    return control.type == "flet_phonebook"
        ? PhonebookService(control: control)
        : null;
  }
}

class PhonebookService extends FletService {
  PhonebookService({required super.control});

  @override
  void init() {
    super.init();
    control.addInvokeMethodListener(_onMethod);
  }

  @override
  void dispose() {
    control.removeInvokeMethodListener(_onMethod);
    super.dispose();
  }

  Future<dynamic> _onMethod(String name, dynamic args) async {
    if (name != "get_contacts") throw Exception("Unknown method: $name");
    final status =
        await FlutterContacts.permissions.request(PermissionType.read);
    if (status != PermissionStatus.granted &&
        status != PermissionStatus.limited) {
      return null;
    }
    final all = await FlutterContacts.getAll(
      properties: {ContactProperty.name, ContactProperty.phone},
    );
    return jsonEncode([
      for (final c in all)
        if ((c.displayName ?? "").isNotEmpty && c.phones.isNotEmpty)
          {
            "name": c.displayName,
            "other": [
              if ((c.name?.nickname ?? "").isNotEmpty) c.name!.nickname,
            ],
            "phones": {for (final p in c.phones) p.number}.toList(),
          }
    ]);
  }
}
