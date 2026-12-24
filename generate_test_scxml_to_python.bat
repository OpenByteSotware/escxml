
REM python converter\escxmlc.py  --backend python --output generated --name --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\cpp_stage1_pass_fail.scxml --backend python --output generated --name py_stage1 --explicit-final pass
python converter\escxmlc.py converter\tests\fixtures\cpp_stage2_parallel_pass_fail.scxml --backend python --output generated --name stage2_parallel_pass --explicit-final pass
python converter\escxmlc.py converter\tests\fixtures\cpp_stage11_numeric_pass_fail.scxml --backend python --output generated --name stage11_numeric_pass --explicit-final pass
python converter\escxmlc.py converter\tests\fixtures\cpp_stage10_assign_pass_fail.scxml --backend python --output generated --name stage10_assign_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test505.scxml --backend python --output generated --name w3c_test505 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test506.scxml --backend python --output generated --name w3c_test506 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test533.scxml --backend python --output generated --name w3c_test533 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test407.scxml --backend python --output generated --name w3c_test407 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test409.scxml --backend python --output generated --name w3c_test409 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test413.scxml --backend python --output generated --name w3c_test413 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test417.scxml --backend python --output generated --name w3c_test417 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test144.scxml --backend python --output generated --name w3c_test144 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test310.scxml --backend python --output generated --name w3c_test310 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test318.scxml --backend python --output generated --name w3c_test318 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test319.scxml --backend python --output generated --name w3c_test319 --explicit-final pass



python converter\tests\check_python_multimachine.py

python converter\build_python.py --output generated

exit /b 0





python converter\escxmlc.py converter\tests\fixtures\cpp_stage34_external_delivery_pass_fail.scxml --backend cpp --output generated --name cpp_stage34_external_delivery_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage32_parity_pass_fail.scxml --backend cpp --output generated --name cpp_stage32_parity_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage31_numeric_edges_pass_fail.scxml --backend cpp --output generated --name cpp_stage31_numeric_edges_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage30_numeric_coercion_pass_fail.scxml --backend cpp --output generated --name cpp_stage30_numeric_coercion_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage29_string_tree_pass_fail.scxml --backend cpp --output generated --name cpp_stage29_string_tree_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\cpp_stage28_array_tree_pass_fail.scxml --backend cpp --output generated --name cpp_stage28_array_tree_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\cpp_stage27_scalar_pass_fail.scxml --backend cpp --output generated --name cpp_stage27_scalar_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage26_tree_pass_fail.scxml --backend cpp --output generated --name cpp_stage26_tree_pass --explicit-final pass




python converter\escxmlc.py converter\tests\fixtures\cpp_stage24_regex_pass_fail.scxml --backend cpp --output generated --name cpp_stage24_regex_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage23_transform_pass_fail.scxml --backend cpp --output generated --name cpp_stage23_transform_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage22_strings_pass_fail.scxml --backend cpp --output generated --name cpp_stage22_strings_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage21_utf16_pass_fail.scxml --backend cpp --output generated --name cpp_stage21_utf16_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage20_splice_sort_dynamic_pass_fail.scxml --backend cpp --output generated --name cpp_stage20_splice_sort_dynamic_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\cpp_stage19_slicing_copying_pass_fail.scxml --backend cpp --output generated --name cpp_stage19_slicing_copying_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\cpp_stage18_mutations_search_pass_fail.scxml --backend cpp --output generated --name cpp_stage18_mutations_search_pass --explicit-final pass




python converter\escxmlc.py converter\tests\fixtures\cpp_stage17_arrays_pass_fail.scxml --backend cpp --output generated --name cpp_stage17_arrays_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage16_coercion_pass_fail.scxml --backend cpp --output generated --name cpp_stage16_coercion_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage15_comparisons_pass_fail.scxml --backend cpp --output generated --name cpp_stage15_comparisions_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage14_logical_pass_fail.scxml --backend cpp --output generated --name cpp_stage14_logical_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\cpp_stage13_truthiness_pass_fail.scxml --backend cpp --output generated --name cpp_stage13_truthiness_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage12_tagged_pass_fail.scxml --backend cpp --output generated --name cpp_stage12_tagged_values_pass --explicit-final pass




python converter\escxmlc.py converter\tests\fixtures\cpp_stage9_idlocation_pass_fail.scxml --backend cpp --output generated --name stage9_idlocation_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\cpp_stage8_cancel_expr_pass_fail.scxml --backend cpp --output generated --name cpp_stage8_cancel_expr_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\cpp_stage7_cancel_pass_fail.scxml --backend cpp --output generated --name cpp_stage7_cancel_pass --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage6_delayed_pass_fail.scxml --backend cpp --output generated --name cpp_stage6_delayed_pass --explicit-final pass


python converter/escxmlc.py converter/tests/fixtures/cpp_stage1_pass_fail.scxml --backend cpp -o generated --name cpp_stage1 --explicit-final pass



python converter\escxmlc.py converter\tests\fixtures\cpp_stage3_event_prefix_pass_fail.scxml --backend cpp --output generated --name cpp_stage3_event_prefix


python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test396.scxml --backend cpp --output generated --name w3c_adapt_test396_cpp


python converter\escxmlc.py conformance\w3c\mandatory\Auto\test396.scxml --backend cpp --output generated --name w3c_test396_pass_cpp --explicit-final pass


python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test399.scxml --backend cpp --output generated --name w3c_adapt_test399

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test399.scxml --backend cpp --output generated --name w3c_test399_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage94_semantic_validation.scxml --backend cpp --output generated --name stage94_semantic_validation
python converter\escxmlc.py converter\tests\fixtures\stage95_limits.scxml --backend cpp --output generated --name stage95_limits
python converter\escxmlc.py converter\tests\fixtures\stage96_ecmascript.scxml --backend cpp --output generated --name ecmascript96
python converter\escxmlc.py converter\tests\fixtures\stage97_ecmascript.scxml --backend cpp --output generated --name ecmascript97
python converter\escxmlc.py converter\tests\fixtures\stage98_typed_numeric.scxml --backend cpp --output generated --name ecmascript98
python converter\escxmlc.py converter\tests\fixtures\stage99_number.scxml --backend cpp --output generated --name stage99_number
python converter\escxmlc.py converter\tests\fixtures\stage100_typed_comparisons.scxml --backend cpp --output generated --name stage100_typed_comparisons
python converter\escxmlc.py converter\tests\fixtures\stage101_tagged_values.scxml --backend cpp --output generated --name stage101_tagged_values
python converter\escxmlc.py converter\tests\fixtures\stage102_null_undefined_truthiness.scxml --backend cpp --output generated --name stage102_null_undefined_truthiness
python converter\escxmlc.py converter\tests\fixtures\stage103_strings.scxml --backend cpp --output generated --name stage103_strings
python converter\escxmlc.py converter\tests\fixtures\stage104_utf16.scxml --backend cpp --output generated --name stage104_utf16
python converter\escxmlc.py converter\tests\fixtures\stage105_string_index_length.scxml --backend cpp --output generated --name stage105_string_index_length
python converter\escxmlc.py converter\tests\fixtures\stage106_string_methods.scxml --backend cpp --output generated --name stage106_string_methods
python converter\escxmlc.py converter\tests\fixtures\stage107_string_ranges.scxml --backend cpp --output generated --name stage107_string_ranges
python converter\escxmlc.py converter\tests\fixtures\stage108_string_search.scxml --backend cpp --output generated --name stage108_string_search
python converter\escxmlc.py converter\tests\fixtures\stage109_replace.scxml --backend cpp --output generated --name stage109_replace
python converter\escxmlc.py converter\tests\fixtures\stage110_regex_replace.scxml --backend cpp --output generated --name stage110_regex_replace
python converter\escxmlc.py converter\tests\fixtures\stage111_w3c_test310.scxml --backend cpp --output generated --name stage111_w3c_test310
python converter\escxmlc.py converter/tests/fixtures/stage112_w3c_condition_error.scxml --backend cpp --output generated --name stage112_w3c_condition_error
python converter\escxmlc.py converter/tests/fixtures/stage113_w3c_raise_order.scxml --backend cpp --output generated --name stage113_w3c_raise_order
python converter\escxmlc.py converter/tests/fixtures/stage114_w3c_executable_error.scxml --backend cpp --output generated --name stage114_w3c_executable_error
python converter\escxmlc.py converter/tests/fixtures/stage116_w3c_done_state.scxml --backend cpp --output generated --name stage116_w3c_done_state
python converter\escxmlc.py converter/tests/fixtures/stage117_w3c_parallel_done.scxml --backend cpp --output generated --name stage117_w3c_parallel_done
python converter\escxmlc.py converter/tests/fixtures/stage118_w3c_donedata.scxml --backend cpp --output generated --name stage118_w3c_donedata
python converter\escxmlc.py converter\tests\fixtures\structural.scxml --backend cpp --output generated --name structural
python converter\escxmlc.py C:\projects\SourceCode\git_repos\open_source\escxml\converter\tests\fixtures\stage88_late_binding.scxml --backend cpp --output generated --name late_binding
python converter\escxmlc.py C:\projects\SourceCode\git_repos\open_source\escxml\converter\tests\fixtures\stage87_datamodel_in.scxml --backend cpp --output generated --name datamodel_in

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test144.scxml --backend cpp --output generated --name w3c_test144_pass --explicit-final pass


python converter\escxmlc.py converter/tests/fixtures/stage119_w3c_event_scope.scxml --backend cpp --output generated --name stage119_w3c_event_scope

python converter\escxmlc.py converter\tests\fixtures\stage121_w3c_system_variables.scxml --backend cpp --output generated --name stage121_w3c_system_variables

python converter\escxmlc.py converter/tests/fixtures/stage120_w3c_system_context.scxml --backend cpp --output generated --name stage120_w3c_system_context

python converter\escxmlc.py converter\tests\fixtures\stage122_w3c_event_metadata.scxml --backend cpp --output generated --name stage122_w3c_event_metadata

python converter\escxmlc.py converter\tests\fixtures\stage123_w3c_early_binding.scxml --backend cpp --output generated --name stage123_w3c_early_binding

python converter\escxmlc.py converter\tests\fixtures\stage123_w3c_late_binding.scxml --backend cpp --output generated --name stage123_w3c_late_binding

python converter\escxmlc.py converter\tests\fixtures\stage124_w3c_transition_domains.scxml --backend cpp --output generated --name stage124_w3c_transition_domains

python converter\escxmlc.py converter\tests\fixtures\stage125_w3c_history.scxml --backend cpp --output generated --name stage125_w3c_history

python converter\escxmlc.py converter\tests\fixtures\stage126_w3c_eventless_first.scxml --backend cpp --output generated --name stage126_w3c_eventless_first

python converter\escxmlc.py converter\tests\fixtures\stage126_w3c_microstep_order.scxml --backend cpp --output generated --name stage126_w3c_microstep_order

python converter\escxmlc.py converter\tests\fixtures\stage126_w3c_optimal_set.scxml --backend cpp --output generated --name stage126_w3c_optimal_set

python converter\escxmlc.py converter\tests\fixtures\stage127_w3c_error_queue.scxml --backend cpp --output generated --name stage127_w3c_error_queue

python converter\escxmlc.py converter\tests\fixtures\stage127_w3c_invoke_external_order.scxml --backend cpp --output generated --name stage127_w3c_invoke_external_order

python converter\escxmlc.py converter\tests\fixtures\stage128_parent.scxml --backend cpp --output generated --name stage128_parent

python converter\escxmlc.py converter\tests\fixtures\stage129_parent.scxml --backend cpp --output generated --name stage129_parent

python converter\escxmlc.py conformance\w3c\official\ecmascript\test355.scxml --backend cpp --output generated --name w3c_test355

python converter\escxmlc.py conformance\w3c\official\ecmascript\test364.scxml --backend cpp --output generated --name w3c_test364

python converter\escxmlc.py conformance\w3c\official\ecmascript\test576.scxml --backend cpp --output generated --name w3c_test376

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test355.scxml --backend cpp --output generated --name w3c_adapt_test355
 
python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test364.scxml --backend cpp --output generated --name w3c_adapt_test364

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test576.scxml --backend cpp --output generated --name w3c_adapt_test576



python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test375.scxml --backend cpp --output generated --name w3c_adapt_test375

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test376.scxml --backend cpp --output generated --name w3c_adapt_test376

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test377.scxml --backend cpp --output generated --name w3c_adapt_test377

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test378.scxml --backend cpp --output generated --name w3c_adapt_test378

python converter\escxmlc.py conformance\w3c\official\ecmascript\test375.scxml --backend cpp --output generated --name w3c_test375

python converter\escxmlc.py conformance\w3c\official\ecmascript\test376.scxml --backend cpp --output generated --name w3c_test376

python converter\escxmlc.py conformance\w3c\official\ecmascript\test377.scxml --backend cpp --output generated --name w3c_test377

python converter\escxmlc.py conformance\w3c\official\ecmascript\test378.scxml --backend cpp --output generated --name w3c_test378



python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test372.scxml --backend cpp --output generated --name w3c_adapt_test372

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test570.scxml --backend cpp --output generated --name w3c_adapt_test570

python converter\escxmlc.py conformance\w3c\official\ecmascript\test372.scxml --backend cpp --output generated --name w3c_test372

python converter\escxmlc.py conformance\w3c\official\ecmascript\test570.scxml --backend cpp --output generated --name w3c_test570

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test415.scxml --backend cpp --output generated --name w3c_adapt_test415

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test416.scxml --backend cpp --output generated --name w3c_adapt_test416

python converter\escxmlc.py conformance\w3c\official\ecmascript\test415.scxml --backend cpp --output generated --name w3c_test415

python converter\escxmlc.py conformance\w3c\official\ecmascript\test416.scxml --backend cpp --output generated --name w3c_test416


python converter\escxmlc.py conformance\w3c\official\ecmascript\test396.scxml --backend cpp --output generated --name w3c_test396

python converter\escxmlc.py conformance\w3c\official\ecmascript\test399.scxml --backend cpp --output generated --name w3c_test399

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test503.scxml --backend cpp --output generated --name w3c_adapt_test503

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test412.scxml --backend cpp --output generated --name w3c_adapt_test412


python converter\escxmlc.py conformance\w3c\official\ecmascript\test503.scxml --backend cpp --output generated --name w3c_test503

python converter\escxmlc.py conformance\w3c\official\ecmascript\test412.scxml --backend cpp --output generated --name w3c_test412

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test387.scxml --backend cpp --output generated --name w3c_adapt_test387 

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test388.scxml --backend cpp --output generated --name  w3c_adapt_test388

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test579.scxml --backend cpp --output generated --name w3c_adapt_test579

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test580.scxml --backend cpp --output generated --name w3c_adapt_test580


python converter\escxmlc.py conformance\w3c\official\ecmascript\test387.scxml --backend cpp --output generated --name w3c_test387

python converter\escxmlc.py conformance\w3c\official\ecmascript\test388.scxml --backend cpp --output generated --name w3c_test388

python converter\escxmlc.py conformance\w3c\official\ecmascript\test579.scxml --backend cpp --output generated --name w3c_test579

python converter\escxmlc.py conformance\w3c\official\ecmascript\test580.scxml --backend cpp --output generated --name w3c_test580



python converter\escxmlc.py conformance\w3c\official\ecmascript\test403.scxml --backend cpp --output generated --name w3c_test403 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test404.scxml --backend cpp --output generated --name w3c_test404 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test405.scxml --backend cpp --output generated --name w3c_test405 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test406.scxml --backend cpp --output generated --name w3c_test406 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test411.scxml --backend cpp --output generated --name w3c_test411 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test419.scxml --backend cpp --output generated --name w3c_test419 --explicit-final pass


python converter\escxmlc.py conformance\w3c\official\ecmascript\test504.scxml --backend cpp --output generated --name w3c_test504 --explicit-final pass




python converter\escxmlc.py conformance\w3c\official\ecmascript\test421.scxml --backend cpp --output generated --name w3c_test421 --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage144_external.scxml --cpp-external-host converter/tests/fixtures/cpp_external_test_host.cpp --backend cpp --output generated --name w3c_test144_external --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\01_number.scxml --cpp-external-host converter/tests/fixtures/cpp_external_test_host.cpp --backend cpp --output generated --name number_test --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\02_boolean.scxml --cpp-external-host converter/tests/fixtures/cpp_external_test_host.cpp --backend cpp --output generated --name boolean_test --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\03_string.scxml --cpp-external-host converter/tests/fixtures/cpp_external_test_host.cpp --backend cpp --output generated --name string_test --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\04_mixed.scxml --cpp-external-host converter/tests/fixtures/cpp_external_test_host.cpp --backend cpp --output generated --name mixed_test --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\05_nested.scxml --cpp-external-host converter/tests/fixtures/cpp_external_test_host.cpp --backend cpp --output generated --name nested_test --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\06_context.scxml --cpp-external-host converter/tests/fixtures/cpp_external_test_host.cpp --backend cpp --output generated --name context_test --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check401_402_error_event.scxml --backend cpp --output generated --name w3c_test402 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check330_event_fields.scxml --backend cpp --output generated --name w3c_test330 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check325_ioprocessors.scxml --backend cpp --output generated --name w3c_test325 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check321_323_system.scxml --backend cpp --output generated --name w3c_test321 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check294_donedata.scxml --backend cpp --output generated --name w3c_test294 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check280_late.scxml --backend cpp --output generated --name w3c_test280 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check279_early.scxml --backend cpp --output generated --name w3c_test279 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check158_order.scxml --backend cpp --output generated --name w3c_test158 --explicit-final pass



python converter\escxmlc.py conformance\w3c\official\ecmascript\b159_abandon_invalid_delay.scxml --backend cpp --output generated --name w3c_test159 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\b159_no_following_raise.scxml --backend cpp --output generated --name w3c_test159no --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\b309_bad_condition.scxml --backend cpp --output generated --name w3c_test309 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\b344_error_condition.scxml --backend cpp --output generated --name w3c_test344 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\b401_platform_error.scxml --backend cpp --output generated --name w3c_test401 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\b402_recovery.scxml --backend cpp --output generated --name w3c_test402_rec --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\c422_parent.scxml --backend cpp --output generated --name w3c_test422_parent --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\c423_parent.scxml --backend cpp --output generated --name w3c_test423_parent --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage148_test423_parent.scxml --backend cpp --output generated --name w3c_fix_test_adapt_423_parent --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage149_test422_parent.scxml --backend cpp --output generated --name w3c_fix_test422 --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage_ecma_numeric_math_time.scxml --backend cpp --output generated --name ecma_math_time --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\numeric_round_edges.scxml --backend cpp --output generated --name numeric_round_edges --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage_numeric_sign_pass_fail.scxml --backend cpp --output generated --name numeric_sign_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage_numeric_cbrt_pass_fail.scxml --backend cpp --output generated --name numeric_cbrt_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\math_constants_pass_fail.scxml --backend cpp --output generated --name math_constants_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage3_math_functions_pass_fail.scxml --backend cpp --output generated --name math_function_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage4_numeric_extensions.scxml --backend cpp --output generated --name numeric_extensions_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage5_hyperbolic_pass_fail.scxml --backend cpp --output generated --name math_hyperbolic_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage6_inverse_hyperbolic_pass_fail.scxml --backend cpp --output generated --name math_inverse_hyper_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\math_loge_pass_fail.scxml --backend cpp --output generated --name math_loge_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\remainder_special_value_test.scxml --backend cpp --output generated --name remainder_special_value_test_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\remainder_arithmetic_test.scxml --backend cpp --output generated --name remainder_arth_test_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage9_pow_pass_fail.scxml --backend cpp --output generated --name math_pow_pass_fail --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage10_numeric_semantics_pass_fail.scxml --backend cpp --output generated --name numeric_semantics_pass --explicit-final pass




python converter\escxmlc.py converter\tests\fixtures\stage11_array_pass_fail.scxml --backend cpp --output generated --name array_length_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage12_array_write_pass_fail.scxml --backend cpp --output generated --name array_write_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage13_foreach_pass_fail.scxml --backend cpp --output generated --name foreach_construct_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_16_nested.scxml --backend cpp --output generated --name test_foreach_nested_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_15_reverse_weight.scxml --backend cpp --output generated --name test_foreach_reverse_weight_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_14_large.scxml --backend cpp --output generated --name test_foreach_large_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_13_decimal.scxml --backend cpp --output generated --name test_foreach_decimal_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_12_zero_values.scxml --backend cpp --output generated --name test_foreach_values_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_11_index_binding.scxml --backend cpp --output generated --name test_foreach_index_binding_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_10_mutation.scxml --backend cpp --output generated --name test_foreach_mutation_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_09_conditional.scxml --backend cpp --output generated --name test_foreach_conditional_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_08_no_index.scxml --backend cpp --output generated --name test_foreach_no_index_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_07_item_final.scxml --backend cpp --output generated --name test_foreach_item_final_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_06_order.scxml --backend cpp --output generated --name test_foreach_order_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_05_negative.scxml --backend cpp --output generated --name test_foreach_negative_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_04_single.scxml --backend cpp --output generated --name test_foreach_single_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_03_empty.scxml --backend cpp --output generated --name test_foreach_empty_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_02_index.scxml --backend cpp --output generated --name test_foreach_index_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_01_sum.scxml --backend cpp --output generated --name test_foreach_sum_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage15_array_methods_pass_fail.scxml --backend cpp --output generated --name array_methods_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage16_array_indexof_pass_fail.scxml --backend cpp --output generated --name array_indexof_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage17_array_lastindexof_pass_fail.scxml --backend cpp --output generated --name array_lastindexof_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage18_array_includes_pass_fail.scxml --backend cpp --output generated --name array_includes_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage19_array_search_semantics_pass_fail.scxml --backend cpp --output generated --name array_search_semantics_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage20_array_slice_pass_fail.scxml --backend cpp --output generated --name array_slice_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage21_array_concat_reverse_pass_fail.scxml --backend cpp --output generated --name array_concat_reverse_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage22_array_operations_pass_fail.scxml --backend cpp --output generated --name array_operations_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage22_splice_insert_pass_fail.scxml --backend cpp --output generated --name array_splice_insert_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage23_splice_insert_pass_fail.scxml --backend cpp --output generated --name array_splice_insert_2_pass --explicit-final pass


python converter\escxmlc.py conformance\w3c\mandatory\ManualAsAuto\test415a.scxml --backend cpp --output generated --name w3c_mand_test415a --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\ManualAsAuto\test314a.scxml --backend cpp --output generated --name w3c_mand_test314a --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\ManualAsAuto\test313a.scxml --backend cpp --output generated --name w3c_mand_test313a --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\ManualAsAuto\test307a.scxml --backend cpp --output generated --name w3c_mand_test307a --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\ManualAsAuto\test230a.scxml --backend cpp --output generated --name w3c_mand_test230a --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\tagged_condition_pass_fail.scxml --backend cpp --output generated --name tagged_condition_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\event_payload_tagged.scxml --backend cpp --output generated --name event_payload_tagged_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\coercion_pass_fail.scxml --backend cpp --output generated --name paylaod_coercion_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\explicit_final_cpp17_timer.scxml --backend cpp --output generated --name explicit_final_timer_test_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\test230a-child-timer-pass-fail.scxml --backend cpp --output generated --name test_child_timer_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\tagged_event_assignment_pass_fail.scxml --backend cpp --output generated --name tagged_event_assignment_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\invoke_external_autoforward_pass_fail.scxml --backend cpp --output generated --name invoke_external_autoforward_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\worker_harness_pass_fail.scxml --backend cpp --output generated --name worker_harness_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\log_pass_fail.scxml --backend cpp --output generated --name log_tag_pass --explicit-final pass



python converter\escxmlc.py converter\tests\numeric_coercion_pass_fail.scxml --backend cpp --output generated --name numeric_coercion_fix_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\event_delivery_test230a_pass_fail.scxml --backend cpp --output generated --name event_delivery_test_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\test230a_invoke_completion_pass_fail.scxml --backend cpp --output generated --name invoke_completion_test_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\event_payload_tagged_regression.scxml --backend cpp --output generated --name event_payload_tagged_regression_test_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\negative_array_pass_fail.scxml --backend cpp --output generated --name negative_array_fix_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test580.scxml --backend cpp --output generated --name w3c_test580_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test579.scxml --backend cpp --output generated --name w3c_test579_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test576.scxml --backend cpp --output generated --name w3c_test576_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test570.scxml --backend cpp --output generated --name w3c_test570_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test554.scxml --backend cpp --output generated --name w3c_test554_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test553.scxml --backend cpp --output generated --name w3c_test553_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test552.scxml --backend cpp --output generated --name w3c_test552_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test551.scxml --backend cpp --output generated --name w3c_test551_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test550.scxml --backend cpp --output generated --name w3c_test550_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test533.scxml --backend cpp --output generated --name w3c_test533_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test530.scxml --backend cpp --output generated --name w3c_test530_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test529.scxml --backend cpp --output generated --name w3c_test529_pass --explicit-final pass



python converter\escxmlc.py conformance\w3c\mandatory\Auto\test528.scxml --backend cpp --output generated --name w3c_test528_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test527.scxml --backend cpp --output generated --name w3c_test527_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test525.scxml --backend cpp --output generated --name w3c_test525_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test521.scxml --backend cpp --output generated --name w3c_test521_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test506.scxml --backend cpp --output generated --name w3c_test506_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test505.scxml --backend cpp --output generated --name w3c_test505_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test504.scxml --backend cpp --output generated --name w3c_test504_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test503.scxml --backend cpp --output generated --name w3c_test503_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test501.scxml --backend cpp --output generated --name w3c_test501_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test500.scxml --backend cpp --output generated --name w3c_test500_pass --explicit-final pass


python converter\escxmlc.py conformance\w3c\mandatory\Auto\test496.scxml --backend cpp --output generated --name w3c_test496_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test495.scxml --backend cpp --output generated --name w3c_test495_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test488.scxml --backend cpp --output generated --name w3c_test488_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test487.scxml --backend cpp --output generated --name w3c_test487_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test423.scxml --backend cpp --output generated --name w3c_test423_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test422.scxml --backend cpp --output generated --name w3c_test422_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test421.scxml --backend cpp --output generated --name w3c_testr421_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test419.scxml --backend cpp --output generated --name w3c_test419_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test417.scxml --backend cpp --output generated --name w3c_test417_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test416.scxml --backend cpp --output generated --name w3c_test416_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test413.scxml --backend cpp --output generated --name w3c_test413_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test412.scxml --backend cpp --output generated --name w3c_test412_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test411.scxml --backend cpp --output generated --name w3c_test411_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test409.scxml --backend cpp --output generated --name w3c_test409_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test407.scxml --backend cpp --output generated --name w3c_test407_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test406.scxml --backend cpp --output generated --name w3c_test406_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test405.scxml --backend cpp --output generated --name w3c_test405_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test404.scxml --backend cpp --output generated --name w3c_test404_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test403c.scxml --backend cpp --output generated --name w3c_test403c_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test403b.scxml --backend cpp --output generated --name w3c_test403b_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test403a.scxml --backend cpp --output generated --name w3c_test403a_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test402.scxml --backend cpp --output generated --name w3c_test402_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test401.scxml --backend cpp --output generated --name w3c_test401_pass --explicit-final pass


python converter\escxmlc.py conformance\w3c\mandatory\Auto\test388.scxml --backend cpp --output generated --name w3c_test388_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test387.scxml --backend cpp --output generated --name w3c_test387_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test378.scxml --backend cpp --output generated --name w3c_test378_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test377.scxml --backend cpp --output generated --name w3c_test377_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test376.scxml --backend cpp --output generated --name w3c_test376_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test375.scxml --backend cpp --output generated --name w3c_test375_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test372.scxml --backend cpp --output generated --name w3c_test372_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test364.scxml --backend cpp --output generated --name w3c_test364_pass --explicit-final pass


python converter\escxmlc.py conformance\w3c\mandatory\Auto\test355.scxml --backend cpp --output generated --name w3c_test355_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test354.scxml --backend cpp --output generated --name w3c_test354_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test352.scxml --backend cpp --output generated --name w3c_test352_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test351.scxml --backend cpp --output generated --name w3c_test351_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test350.scxml --backend cpp --output generated --name w3c_test350_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test349.scxml --backend cpp --output generated --name w3c_test349_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test348.scxml --backend cpp --output generated --name w3c_test348_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test347.scxml --backend cpp --output generated --name w3c_test347_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test346.scxml --backend cpp --output generated --name w3c_test346_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test344.scxml --backend cpp --output generated --name w3c_test344_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test343.scxml --backend cpp --output generated --name w3c_test343_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test342.scxml --backend cpp --output generated --name w3c_test342_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test339.scxml --backend cpp --output generated --name w3c_test339_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test338.scxml --backend cpp --output generated --name w3c_test338_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test337.scxml --backend cpp --output generated --name w3c_test337_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test336.scxml --backend cpp --output generated --name w3c_test336_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test335.scxml --backend cpp --output generated --name w3c_test335_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test333.scxml --backend cpp --output generated --name w3c_test333_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test332.scxml --backend cpp --output generated --name w3c_test332_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test331.scxml --backend cpp --output generated --name w3c_test331_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test330.scxml --backend cpp --output generated --name w3c_test330_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test329.scxml --backend cpp --output generated --name w3c_test329_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test326.scxml --backend cpp --output generated --name w3c_test326_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test325.scxml --backend cpp --output generated --name w3c_test325_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test324.scxml --backend cpp --output generated --name w3c_test324_pass --explicit-final pass


python converter\escxmlc.py conformance\w3c\mandatory\Auto\test323.scxml --backend cpp --output generated --name w3c_test323_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test322.scxml --backend cpp --output generated --name w3c_test322_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test321.scxml --backend cpp --output generated --name w3c_test321_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test319.scxml --backend cpp --output generated --name w3c_test319_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test318.scxml --backend cpp --output generated --name w3c_test318_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test312.scxml --backend cpp --output generated --name w3c_test312_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test311.scxml --backend cpp --output generated --name w3c_test311_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test310.scxml --backend cpp --output generated --name w3c_test310_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test309.scxml --backend cpp --output generated --name w3c_test309_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test304.scxml --backend cpp --output generated --name w3c_test304_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test303.scxml --backend cpp --output generated --name w3c_test303_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test302.scxml --backend cpp --output generated --name w3c_test302_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test298.scxml --backend cpp --output generated --name w3c_test298_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test294.scxml --backend cpp --output generated --name w3c_test294_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test287.scxml --backend cpp --output generated --name w3c_test287_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test286.scxml --backend cpp --output generated --name w3c_test286_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test280.scxml --backend cpp --output generated --name w3c_test280_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test279.scxml --backend cpp --output generated --name w3c_test279_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test277.scxml --backend cpp --output generated --name w3c_test277_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test276.scxml --backend cpp --output generated --name w3c_test276_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test253.scxml --backend cpp --output generated --name w3c_test253_pass --explicit-final pass


python converter\escxmlc.py conformance\w3c\mandatory\Auto\test252.scxml --backend cpp --output generated --name w3c_test252_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test247.scxml --backend cpp --output generated --name w3c_test247_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test245.scxml --backend cpp --output generated --name w3c_test245_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test244.scxml --backend cpp --output generated --name w3c_test244_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test243.scxml --backend cpp --output generated --name w3c_test243_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test242.scxml --backend cpp --output generated --name w3c_test242_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test241.scxml --backend cpp --output generated --name w3c_test241_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test240.scxml --backend cpp --output generated --name w3c_test240_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test239.scxml --backend cpp --output generated --name w3c_test239_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test237.scxml --backend cpp --output generated --name w3c_test237_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test236.scxml --backend cpp --output generated --name w3c_test236_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test235.scxml --backend cpp --output generated --name w3c_test235_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test234.scxml --backend cpp --output generated --name w3c_test234_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test233.scxml --backend cpp --output generated --name w3c_test233_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test232.scxml --backend cpp --output generated --name w3c_test232_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test229.scxml --backend cpp --output generated --name w3c_test229_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test228.scxml --backend cpp --output generated --name w3c_test228_pass --explicit-final pass




python converter\escxmlc.py conformance\w3c\mandatory\Auto\test226.scxml --backend cpp --output generated --name w3c_test226_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test225.scxml --backend cpp --output generated --name w3c_test225_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test224.scxml --backend cpp --output generated --name w3c_test224_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test223.scxml --backend cpp --output generated --name w3c_test223_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test220.scxml --backend cpp --output generated --name w3c_test220_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test216.scxml --backend cpp --output generated --name w3c_test216_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test215.scxml --backend cpp --output generated --name w3c_test215_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test210.scxml --backend cpp --output generated --name w3c_test210_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test208.scxml --backend cpp --output generated --name w3c_test208_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test207.scxml --backend cpp --output generated --name w3c_test207_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test205.scxml --backend cpp --output generated --name w3c_test205_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test200.scxml --backend cpp --output generated --name w3c_test200_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test199.scxml --backend cpp --output generated --name w3c_test199_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test198.scxml --backend cpp --output generated --name w3c_test198_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test194.scxml --backend cpp --output generated --name w3c_test194_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test192.scxml --backend cpp --output generated --name w3c_test192_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test191.scxml --backend cpp --output generated --name w3c_test191_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test190.scxml --backend cpp --output generated --name w3c_test190_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test189.scxml --backend cpp --output generated --name w3c_test189_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test187.scxml --backend cpp --output generated --name w3c_test187_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test186.scxml --backend cpp --output generated --name w3c_test186_pass --explicit-final pass






python converter\escxmlc.py conformance\w3c\mandatory\Auto\test185.scxml --backend cpp --output generated --name w3c_test185_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test183.scxml --backend cpp --output generated --name w3c_test183_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test179.scxml --backend cpp --output generated --name w3c_test179_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test176.scxml --backend cpp --output generated --name w3c_test176_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test175.scxml --backend cpp --output generated --name w3c_test175_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test174.scxml --backend cpp --output generated --name w3c_test174_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test173.scxml --backend cpp --output generated --name w3c_test173_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test172.scxml --backend cpp --output generated --name w3c_test172_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test159.scxml --backend cpp --output generated --name w3c_test159_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test158.scxml --backend cpp --output generated --name w3c_test158_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test156.scxml --backend cpp --output generated --name w3c_test156_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test155.scxml --backend cpp --output generated --name w3c_test155_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test153.scxml --backend cpp --output generated --name w3c_test153_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test152.scxml --backend cpp --output generated --name w3c_test152_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test151.scxml --backend cpp --output generated --name w3c_test151_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test150.scxml --backend cpp --output generated --name w3c_test150_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test149.scxml --backend cpp --output generated --name w3c_test149_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test148.scxml --backend cpp --output generated --name w3c_test148_pass --explicit-final pass

python converter\escxmlc.py conformance\w3c\mandatory\Auto\test147.scxml --backend cpp --output generated --name w3c_test147_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\invoke_unbound_pass_fail.scxml --backend cpp --output generated --name invoke_unbounded_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\invalid_assignment_event_type_pass_fail.scxml --backend cpp --output generated --name invalid_assignment_event_type_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\invalid_send_abandon_pass_fail.scxml --backend cpp --output generated --name invalid_send_abandon_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\separate_onexit_blocks_pass_fail.scxml --backend cpp --output generated --name seperate_onexit_blocks_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\separate_onentry_blocks_pass_fail.scxml --backend cpp --output generated --name seperate_onentry_blocks_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\invalid_return_condition_pass_fail.scxml --backend cpp --output generated --name invalid_return_condition_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\send_namelist_param_pass_fail.scxml --backend cpp --output generated --name send_namelist_param_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\parallel_cross_region_pass_fail.scxml --backend cpp --output generated --name parallel_cross_region_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\nonexistent_session_pass_fail.scxml --backend cpp --output generated --name nonexistent_session_pass_fail --explicit-final pass




exit /b 0

REM STOP HERE******************************


REM python converter\escxmlc.py converter/tests/fixtures/benchmark_256_states.scxml --backend c --output generated --name benchmark_256




























REM python converter\escxmlc.py  --backend c --output generated --name w3c_test_pass --explicit-final pass

REM python converter\escxmlc.py  --backend c --output generated --name --explicit-final pass


