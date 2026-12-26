
configure_file("${CMAKE_CURRENT_SOURCE_DIR}/input"
               "${CMAKE_CURRENT_BINARY_DIR}/input" COPYONLY )

configure_file("${CMAKE_CURRENT_SOURCE_DIR}/referenceTape24"
               "${CMAKE_CURRENT_BINARY_DIR}/referenceTape24" COPYONLY )

configure_file("${CMAKE_CURRENT_SOURCE_DIR}/referenceTape25"
               "${CMAKE_CURRENT_BINARY_DIR}/referenceTape25" COPYONLY )

configure_file("${CMAKE_CURRENT_SOURCE_DIR}/same900.py"
               "${CMAKE_CURRENT_BINARY_DIR}/same900.py" COPYONLY )

configure_file("${RESOURCES}/n-092_U_235-ENDF8.0.endf"
               "${CMAKE_CURRENT_BINARY_DIR}/tape20" COPYONLY )

add_test( NAME "Testgroupr01"
          COMMAND ${Python3_EXECUTABLE} "../execute.py"
          WORKING_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}" )

add_test( NAME "Testgroupr01-same900"
          COMMAND ${Python3_EXECUTABLE} "same900.py"
          WORKING_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}" )
set_tests_properties( "Testgroupr01-same900" PROPERTIES DEPENDS "Testgroupr01" )
