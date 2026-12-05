use rpi_plugin_sdk::StbStringRef;

rpi_plugin_sdk::string_handler! {
    fn hello_command(_args, out, _user_data) {
        out.write(r#"{"kind":"message","text":"Hello from the rpi extension."}"#.to_owned());
        0
    }
}

rpi_plugin_sdk::export_plugin!(|api| {
    let Some(register_command) = api.register_command else {
        return 1;
    };
    register_command(
        StbStringRef::from_str("hello-extension"),
        StbStringRef::from_str("Show a greeting from the extension"),
        hello_command,
    )
});
